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

// Load the summary when the page opens
loadMachineSummary();
