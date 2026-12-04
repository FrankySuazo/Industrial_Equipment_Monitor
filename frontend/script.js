const API_URL = "http://127.0.0.1:8000";

// Retrieve the current machine statistics from FastAPI
async function loadMachineSummary() {
  try {
    const response = await fetch(`${API_URL}/machines/summary`);

    if (!response.ok) {
      throw new Error(`HTTP error: ${response.status}`);
    }

    const data = await response.json();

    // Update the HTML elements with API data
    document.getElementById("total-machines").textContent = data.total_machines;
    document.getElementById("normal-count").textContent = data.normal;
    document.getElementById("warning-count").textContent = data.warning;
    document.getElementById("critical-count").textContent = data.critical;
  } catch (error) {
    console.error("Failed to load machine summary:", error);
  }
}

/* Retrieve and display individual machine readings */
async function loadMachines() {
  try {
    const response = await fetch(`${API_URL}/machines`);

    if (!response.ok) {
      throw new Error(`HTTP error: ${response.status}`);
    }

    const machines = await response.json();

    // Find the HTML container for machine information
    const machineList = document.getElementById("machine-list");

    // Clear previous readings to prevent duplicate cards
    machineList.innerHTML = "";

    // Create a card for each machine
    machines.forEach((machine) => {
      const card = document.createElement("div");
      card.className = "machine-card";

      const name = document.createElement("h3");
      name.textContent = machine.name;

      const temperature = document.createElement("p");
      temperature.textContent = `Temperature: ${machine.temperature}°F`;

      const status = document.createElement("p");
      status.textContent = `Status: ${machine.status}`;

      // Apply a CSS class based on the machine's current status
      status.className = `status ${machine.status.toLowerCase()}`;

      // Apply a CSS class based on the machine's status
      status.className = `status ${machine.status.toLowerCase()}`;

      // Add the machine details to the card
      card.append(name, temperature, status);

      // Add the completed card to the dashboard
      machineList.appendChild(card);
    });
  } catch (error) {
    console.error("Failed to load machines:", error);
  }
}

/* Generate new readings and update the dashboard */
async function refreshMachines() {
  const button = document.getElementById("refresh-button");
  const message = document.getElementById("refresh-message");

  try {
    // Prevent repeated clicks while the request is running
    button.disabled = true;
    button.textContent = "Refreshing...";
    message.textContent = "Updating machine readings...";
    message.textContent = "Machine readings updated successfully.";

    // Request new machine readings from FastAPI
    const response = await fetch(`${API_URL}/machines/refresh`, {
      method: "POST",
    });

    if (!response.ok) {
      throw new Error(`HTTP error: ${response.status}`);
    }

    // Reload the dashboard with updated machine readings
    await loadMachineSummary();
    await loadMachines();
    await loadMachineHistory();
  } catch (error) {
    console.error("Failed to refresh machines:", error);
    message.textContent = "Unable to refresh machine readings.";
  } finally {
    button.disabled = false;
    button.textContent = "Refresh Machine Readings";
  }
}

/* Retrieve and display individual machine readings */
async function loadMachines() {
  try {
    const response = await fetch(`${API_URL}/machines`);

    if (!response.ok) {
      throw new Error(`HTTP error: ${response.status}`);
    }

    const machines = await response.json();

    // Find the HTML container for machine information
    const machineList = document.getElementById("machine-list");

    // Clear previous readings to prevent duplicate cards
    machineList.innerHTML = "";

    // Create a card for each machine
    machines.forEach((machine) => {
      const card = document.createElement("div");
      card.className = "machine-card";

      const name = document.createElement("h3");
      name.textContent = machine.name;

      const temperature = document.createElement("p");
      temperature.textContent = `Temperature: ${machine.temperature}°F`;

      const status = document.createElement("p");
      status.textContent = `Status: ${machine.status}`;

      // Add the machine details to the card
      card.append(name, temperature, status);

      // Add the completed card to the dashboard
      machineList.appendChild(card);
    });
  } catch (error) {
    console.error("Failed to load machines:", error);
  }
}

// Retrieve historical readings from the SQLite database
async function loadMachineHistory() {
  try {
    const response = await fetch(`${API_URL}/machines/history`);

    if (!response.ok) {
      throw new Error(`HTTP error: ${response.status}`);
    }

    const history = await response.json();
    const tableBody = document.getElementById("history-table");

    // Remove previous rows before displaying updated history
    tableBody.innerHTML = "";

    // Display the 10 most recently inserted readings
    history.slice(0, 10).forEach((record) => {
      const row = document.createElement("tr");

      const values = [
        record.machine_name,
        `${record.temperature}°F`,
        record.status,
        record.recorded_at ?? "Unknown",
      ];

      values.forEach((value) => {
        const cell = document.createElement("td");
        cell.textContent = value;
        row.appendChild(cell);
      });

      tableBody.appendChild(row);
    });
  } catch (error) {
    console.error("Failed to load machine history:", error);
  }
}

// Load the summary when the page opens
loadMachineSummary();
loadMachines();
loadMachines();
loadMachineHistory();

// Refresh machine readings when tghe button is clicked
document
  .getElementById("refresh-button")
  .addEventListener("click", refreshMachines);
