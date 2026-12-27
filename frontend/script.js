const API_URL = "http://127.0.0.1:8000";

// Store the temperature chart instance
let temperatureChart = null;

// Track the last successful dashboard synchronization
let lastSuccessfulSync = null;

// Update dashboard connection status
function updateConnectionStatus(state) {
  const panel = document.getElementById("connection-panel");
  const label = document.getElementById("connection-label");
  const message = document.getElementById("connection-message");
  const timestamp = document.getElementById("last-synchronized");

  const states = {
    connected: {
      label: "Connected",
      message: "Dashboard data retrieved successfully.",
    },
    synchronizing: {
      label: "Synchronizing",
      message: "Retrieving machine readings...",
    },
    stale: {
      label: "Stale data",
      message: "Dashboard update failed. Displayed readings may be outdated.",
  },
    disconnected: {
      label: "Data unavailable",
      message: "Unable to complete the initial dashboard synchronization.",
  },
  };

  panel.className = `connection-panel ${state}`;

  label.textContent = states[state].label;
  message.textContent = states[state].message;

  timestamp.textContent = lastSuccessfulSync
    ? `Last synchronized: ${lastSuccessfulSync.toLocaleString()}`
    : "Last synchronized: Never";
}


// Determine connection state after a failed synchronization
function handleSynchronizationFailure() {
  if (lastSuccessfulSync === null) {
    updateConnectionStatus("disconnected");
  } else {
    updateConnectionStatus("stale");
  }
}


// Retrieve data from a FastAPI endpoint
async function fetchData(endpoint) {
  const response = await fetch(`${API_URL}${endpoint}`);

  if (!response.ok) {
    throw new Error(`HTTP error: ${response.status}`);
  }

  return await response.json();
}


// Retrieve and distribute dashboard data
async function loadDashboard() {
  updateConnectionStatus("synchronizing");

  // Retrieve each dataset once
  const [summary, machines, history] = await Promise.all([
    fetchData("/machines/summary"),
    fetchData("/machines"),
    fetchData("/machines/history?limit=60"),
  ]);

  // Distribute data to dashboard components
  await Promise.all([
    loadMachineSummary(summary),
    loadMachines(machines),
    loadEquipmentAlerts(machines),
    loadMachineHistory(history),
    loadTemperatureChart(history),
  ]);

  // Record successful dashboard synchronization
  lastSuccessfulSync = new Date();

  updateConnectionStatus("connected");
}


// Retrieve the current machine statistics from FastAPI
async function loadMachineSummary(data) {
  try {
    // Update the HTML elements with API data
    document.getElementById("total-machines").textContent = data.total_machines;
    document.getElementById("normal-count").textContent = data.normal;
    document.getElementById("warning-count").textContent = data.warning;
    document.getElementById("critical-count").textContent = data.critical;
  } catch (error) {
    console.error("Failed to load machines:", error);
    throw error;
  }
}

/* Retrieve and display individual machine readings */
async function loadMachines(machines) {
  try {
    // Find the HTML container for machine information
    const machineList = document.getElementById("machine-list");

    // Clear previous readings to prevent duplicate cards
    machineList.innerHTML = "";

    // Equipment icons
    const machineIcons = {
      "Laser Welder": "⚡",
      Conveyor: "⚙",
      "Cooling System": "❄",
    };

    // Create a card for each machine
    machines.forEach((machine) => {
      const card = document.createElement("div");
      card.className = "machine-card";

      // Apply machine status to the entire card
      card.classList.add(machine.status.toLowerCase());

      // Create the machine header
      const header = document.createElement("div");
      header.className = "machine-header";

      // Equipment icon
      const icon = document.createElement("span");
      icon.className = "machine-icon";
      icon.textContent = machineIcons[machine.name] || "⚙";
      icon.setAttribute("aria-hidden", "true");

      // Machine identification number
      const machineId = document.createElement("span");
      machineId.className = "machine-id";
      machineId.textContent = `MACHINE #${String(machine.id).padStart(3, "0")}`;

      header.append(icon, machineId);

      // Machine name
      const name = document.createElement("h3");
      name.textContent = machine.name;

      // Temperature label
      const temperatureLabel = document.createElement("span");
      temperatureLabel.className = "temperature-label";
      temperatureLabel.textContent = "CURRENT TEMPERATURE";

      // Temperature value
      const temperature = document.createElement("div");
      temperature.className = "temperature-value";
      temperature.textContent = `${machine.temperature}°F`;

      // Calculate gauge percentage
      const minTemperature = 60;
      const maxTemperature = 110;

      const percentage = Math.min(
        100,
        Math.max(
          0,
          ((machine.temperature - minTemperature) /
            (maxTemperature - minTemperature)) *
            100,
        ),
      );

      // Create temperature gauge
      const gauge = document.createElement("div");
      gauge.className = "temperature-gauge";
      gauge.setAttribute("aria-hidden", "true");

      // Create gauge fill
      const gaugeFill = document.createElement("div");
      gaugeFill.className = "gauge-fill";
      gaugeFill.style.width = `${percentage}%`;

      gauge.appendChild(gaugeFill);

      // Create temperature scale
      const scale = document.createElement("div");
      scale.className = "temperature-scale";

      [60, 80, 100, 110].forEach((value) => {
        const label = document.createElement("span");
        label.textContent = `${value}°`;
        scale.appendChild(label);
      });

      // Create machine status
      const status = document.createElement("p");
      status.textContent = machine.status;
      status.className = `status ${machine.status.toLowerCase()}`;

      // Assemble the completed machine card
      card.append(
        header,
        name,
        temperatureLabel,
        temperature,
        gauge,
        scale,
        status,
      );

      // Add the card to the dashboard
      machineList.appendChild(card);
    });
  } catch (error) {
    console.error("Failed to load machines:", error);
    throw error;
  }
}

// Display historical temperature trends
async function loadTemperatureChart(history) {
  try {
    // Exclude older records without timestamps
    const readings = history
      .filter((reading) => reading.recorded_at)
      .slice(0, 60)
      .reverse();

    // Define the machines and their chart colors
    const machineColors = {
      "Laser Welder": "#38bdf8",
      Conveyor: "#a78bfa",
      "Cooling System": "#34d399",
    };

    // Create unique timestamp labels
    const timestamps = [
      ...new Set(readings.map((reading) => reading.recorded_at)),
    ];

    // Create a dataset for each machine
    const datasets = Object.entries(machineColors).map(
      ([machineName, color]) => {
        return {
          label: machineName,

          data: timestamps.map((timestamp) => {
            const reading = readings.find(
              (item) =>
                item.machine_name === machineName &&
                item.recorded_at === timestamp,
            );

            return reading ? reading.temperature : null;
          }),

          borderColor: color,
          backgroundColor: color,
          borderWidth: 2,
          pointRadius: 3,
          pointHoverRadius: 6,
          tension: 0.3,
          spanGaps: false,
        };
      },
    );

    // Add warning and critical threshold lines
    datasets.push(
      {
        label: "Warning threshold",
        data: timestamps.map(() => 80),
        borderColor: "#fbbf24",
        borderDash: [6, 6],
        borderWidth: 1,
        pointRadius: 0,
      },
      {
        label: "Critical threshold",
        data: timestamps.map(() => 100),
        borderColor: "#fb7185",
        borderDash: [6, 6],
        borderWidth: 1,
        pointRadius: 0,
      },
    );

    // Find the chart canvas
    const canvas = document.getElementById("temperature-chart");

    // Remove the previous chart before creating a new one
    if (temperatureChart) {
      temperatureChart.destroy();
    }

    // Create the temperature line chart
    temperatureChart = new Chart(canvas, {
      type: "line",

      data: {
        labels: timestamps,
        datasets: datasets,
      },

      options: {
        responsive: true,
        maintainAspectRatio: false,

        interaction: {
          mode: "index",
          intersect: false,
        },

        plugins: {
          legend: {
            labels: {
              color: "#94a3b8",
              usePointStyle: true,
              padding: 16,
            },
          },
        },

        scales: {
          x: {
            ticks: {
              color: "#94a3b8",
              maxTicksLimit: 6,
            },
            grid: {
              color: "#263449",
            },
          },

          y: {
            min: 60,
            max: 110,

            ticks: {
              color: "#94a3b8",
              stepSize: 10,
              callback: (value) => `${value}°F`,
            },

            grid: {
              color: "#263449",
            },
          },
        },
      },
    });
  } catch (error) {
    console.error("Failed to load temperature chart:", error);
    throw error;
  }
}

/* Refresh machine readings and handle API failures */
async function refreshMachines() {
  const button = document.getElementById("refresh-button");
  const message = document.getElementById("refresh-message");

  try {
    // Disable button while refreshing
    button.disabled = true;
    button.textContent = "Refreshing...";
    message.textContent = "Updating machine readings...";

    updateConnectionStatus("synchronizing");

    // Request new readings from FastAPI
    const response = await fetch(`${API_URL}/machines/refresh`, {
      method: "POST",
    });

    if (!response.ok) {
      throw new Error(`Refresh failed: HTTP ${response.status}`);
    }

    // Reload all dashboard data
    await loadDashboard();

    // Display success only after all requests succeed
    message.textContent = "Machine readings updated successfully.";
  } catch (error) {
    console.error("Dashboard refresh failed:", error);

    handleSynchronizationFailure();

    message.textContent = "Unable to update the dashboard. Please try again.";
  } finally {
    // Restore button regardless of success or failure
    button.disabled = false;
    button.textContent = "Refresh Machine Readings";
  }
}

// Display equipment requiring attention
async function loadEquipmentAlerts(machines) {
  try {
    // Find the alert container
    const alertList = document.getElementById("alert-list");

    // Clear previous alerts
    alertList.innerHTML = "";

    // Filter machines requiring attention
    const alerts = machines.filter(
      (machine) =>
        machine.status === "WARNING" || machine.status === "CRITICAL",
    );

    // Prioritize critical alerts, then highest temperature
    const priority = {
      CRITICAL: 2,
      WARNING: 1,
    };

    alerts.sort(
      (a, b) =>
        priority[b.status] - priority[a.status] ||
        b.temperature - a.temperature,
    );

    // Display the number of active alerts
    const count = document.createElement("div");
    count.className = "alert-count";
    count.textContent = `ACTIVE ALERTS: ${alerts.length}`;

    alertList.appendChild(count);

    // Display healthy system message when no alerts exist
    if (alerts.length === 0) {
      const healthy = document.createElement("div");
      healthy.className = "healthy-system";

      const title = document.createElement("h3");
      title.textContent = "✓ All systems operational";

      const description = document.createElement("p");
      description.textContent =
        "All monitored equipment is operating within normal limits.";

      healthy.append(title, description);
      alertList.appendChild(healthy);

      return;
    }

    // Create an individual card for each alert
    alerts.forEach((machine) => {
      const alert = document.createElement("div");
      alert.className = `alert-card ${machine.status.toLowerCase()}`;

      // Alert header
      const header = document.createElement("div");
      header.className = "alert-header";

      const name = document.createElement("h3");
      name.textContent = machine.name;

      const temperature = document.createElement("span");
      temperature.className = "alert-temperature";
      temperature.textContent = `${machine.temperature}°F`;

      header.append(name, temperature);

      // Machine identification
      const machineId = document.createElement("span");
      machineId.className = "alert-machine-id";
      machineId.textContent = `MACHINE #${String(machine.id).padStart(3, "0")}`;

      // Alert severity
      const severity = document.createElement("p");
      severity.className = "alert-severity";
      severity.textContent = `⚠ ${machine.status}`;

      // Alert description
      const description = document.createElement("p");
      description.className = "alert-description";

      if (machine.status === "CRITICAL") {
        description.textContent =
          "Critical temperature threshold reached. Immediate attention required.";
      } else {
        description.textContent =
          "Elevated temperature. Monitor equipment conditions.";
      }

      // Assemble the alert card
      alert.append(header, machineId, severity, description);

      alertList.appendChild(alert);
    });
  } catch (error) {
    console.error("Failed to load equipment alerts:", error);

    const alertList = document.getElementById("alert-list");

    if (alertList) {
      alertList.textContent = "Equipment alert monitoring unavailable.";
    }

    throw error;
  }
}

// Retrieve historical readings from the SQLite database
async function loadMachineHistory(history) {
  try {
    const tableBody = document.getElementById("history-table");

    // Remove previous rows
    tableBody.innerHTML = "";

    // Handle an empty database
    if (history.length === 0) {
      const row = document.createElement("tr");
      const cell = document.createElement("td");

      cell.colSpan = 4;
      cell.className = "empty-history";
      cell.textContent = "No historical readings available.";

      row.appendChild(cell);
      tableBody.appendChild(row);

      return;
    }

    // Display the 10 most recent readings
    history.slice(0, 10).forEach((record) => {
      const row = document.createElement("tr");

      // Machine name
      const nameCell = document.createElement("td");
      nameCell.textContent = record.machine_name;

      // Temperature
      const temperatureCell = document.createElement("td");
      temperatureCell.textContent = `${record.temperature}°F`;

      // Color-coded status badge
      const statusCell = document.createElement("td");
      const statusBadge = document.createElement("span");

      statusBadge.className = `history-status ${record.status.toLowerCase()}`;

      statusBadge.textContent = record.status;

      statusCell.appendChild(statusBadge);

      // Recorded timestamp
      const timestampCell = document.createElement("td");

      if (record.recorded_at) {
        // SQLite timestamps are stored in UTC
        const timestamp = new Date(record.recorded_at.replace(" ", "T") + "Z");

        timestampCell.textContent = Number.isNaN(timestamp.getTime())
          ? record.recorded_at
          : timestamp.toLocaleString();
      } else {
        timestampCell.textContent = "Not recorded";
      }

      // Assemble the completed table row
      row.append(nameCell, temperatureCell, statusCell, timestampCell);

      tableBody.appendChild(row);
    });
  } catch (error) {
    console.error("Failed to load machine history:", error);
    throw error;
  }
}

// Run refreshMachines() when the Refresh button is clicked
document
  .getElementById("refresh-button")
  .addEventListener("click", refreshMachines);

// Load dashboard data when the page opens
loadDashboard().catch((error) => {
  console.error("Failed to initialize dashboard:", error);

  handleSynchronizationFailure();
});
