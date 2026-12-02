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
        machines.forEach(machine => {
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


// Load the summary when the page opens
loadMachineSummary();
loadMachines();