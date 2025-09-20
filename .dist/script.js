document.addEventListener("DOMContentLoaded", () => {
  fetchResults();
});

document.getElementById("uploadForm").addEventListener("submit", function(event) {
  event.preventDefault(); // Prevent default form submission

  let fileInput = document.getElementById("file");
  if (!fileInput.files.length) {
      alert("Please select a file!");
      return;
  }

  let formData = new FormData();
  formData.append("file", fileInput.files[0]);

  fetch("http://localhost:5000/upload", {
      method: "POST",
      body: formData
  })
  .then(response => response.json())
  .then(data => {
      if (data.message) {
          document.getElementById("successMessage").style.display = "block";
          alert("✅ File uploaded successfully!");
          fetchResults(); // Fetch updated results
      } else {
          alert("❌ Error: " + (data.error || "Something went wrong!"));
      }
  })
  .catch(error => console.error("Upload Error:", error));
});

function fetchResults() {
  fetch("http://localhost:5000/results")
      .then(response => response.json())
      .then(data => {
          // ✅ Update statistics
          document.getElementById("totalStudents").textContent = data.totalStudents;
          document.getElementById("failedStudents").textContent = data.failedStudents;
          document.getElementById("passPercentage").textContent = data.passPercentage + "%";

          // ✅ Populate results table
          let resultsTable = document.getElementById("resultTable");
          resultsTable.innerHTML = "";  // Clear old data

          data.results.forEach(student => {
              let row = document.createElement("tr");
              row.innerHTML = `
                  <td>${student.registerNumber}</td>
                  <td>${student.failedSubjects.length > 0 ? student.failedSubjects.join(", ") : "None"}</td>
                  <td>${student.sgpa}</td>
                  <td>${student.passed}</td>
              `;
              resultsTable.appendChild(row);
          });
      })
      .catch(error => console.error("Error fetching results:", error));
}
