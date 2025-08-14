document.addEventListener("DOMContentLoaded", function () {
  // Add resource functionality for integrated quotes
  const addResourceBtn = document.getElementById("add-resource");
  if (addResourceBtn) {
    addResourceBtn.addEventListener("click", function () {
      const container = document.getElementById("resources-container");
      const resourceCount = container.querySelectorAll(".resource").length + 1;

      const newResource = document.createElement("div");
      newResource.className = "resource";
      newResource.innerHTML = `
                <div class="form-group">
                    <label>Experience Level:</label>
                    <select name="level_${resourceCount}" required>
                        ${Object.entries(levels)
                          .map(
                            ([key, level]) =>
                              `<option value="${key}">${level.name} - $${level.hourly_rate}/hour</option>`
                          )
                          .join("")}
                    </select>
                </div>
                
                <div class="form-group">
                    <label>Hours:</label>
                    <input type="number" name="hours_${resourceCount}" step="0.25" min="0" required>
                </div>
            `;

      container.appendChild(newResource);
    });
  }

  // Any other interactive functionality can be added here
});
