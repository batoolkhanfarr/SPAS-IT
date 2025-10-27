function showPopup() {
  const fileInput = document.getElementById("projectFile");
  if (fileInput.files.length === 0) {
    alert("Please upload a PDF file first.");
    return;
  }
  $("#projectModal").modal("show");
}

document.addEventListener("DOMContentLoaded", function () {
  const popupForm = document.getElementById("popupForm");

  // Cache the container for students
  const studentsContainer = document.getElementById("studentsContainer");
  const addStudentBtn = document.getElementById("addStudentBtn");

  function toggleRemoveButtons() {
    const entries = studentsContainer.querySelectorAll(".student-entry");
    entries.forEach((btnGroup) => {
      const removeBtn = btnGroup.querySelector(".btn-remove-student");
      if (entries.length > 1) {
        removeBtn.style.display = "inline-block";
      } else {
        removeBtn.style.display = "none";
      }
    });
  }

  // Add new student entry
  addStudentBtn.addEventListener("click", function () {
    const studentEntry = document.createElement("div");
    studentEntry.classList.add("form-row", "student-entry", "mb-3");
    studentEntry.innerHTML = `
      <div class="form-group col-md-6">
        <input type="text" name="studentNames[]" class="form-control" placeholder="Student Name" required>
      </div>
      <div class="form-group col-md-5">
        <input type="text" name="studentIDs[]" class="form-control" placeholder="Student ID" required>
      </div>
      <div class="form-group col-md-1 d-flex align-items-end">
        <button type="button" class="btn btn-danger btn-remove-student">&times;</button>
      </div>
    `;
    studentsContainer.appendChild(studentEntry);
    toggleRemoveButtons();
  });

  // Delegate remove button clicks inside studentsContainer
  studentsContainer.addEventListener("click", function (e) {
    if (e.target.classList.contains("btn-remove-student")) {
      const studentEntry = e.target.closest(".student-entry");
      studentsContainer.removeChild(studentEntry);
      toggleRemoveButtons();
    }
  });

  toggleRemoveButtons();

  if (popupForm) {
    popupForm.addEventListener("submit", function (e) {
      e.preventDefault();
      alert("Project Submitted Successfully!");
      $("#projectModal").modal("hide");
      document.getElementById("projectForm").reset();
      document.getElementById("popupForm").reset();

      // Reset studentsContainer to one empty student input
      studentsContainer.innerHTML = `
        <div class="form-row student-entry mb-3">
          <div class="form-group col-md-6">
            <input type="text" name="studentNames[]" class="form-control" placeholder="Student Name" required>
          </div>
          <div class="form-group col-md-5">
            <input type="text" name="studentIDs[]" class="form-control" placeholder="Student ID" required>
          </div>
          <div class="form-group col-md-1 d-flex align-items-end">
            <button type="button" class="btn btn-danger btn-remove-student" style="display:none;">&times;</button>
          </div>
        </div>
      `;

      toggleRemoveButtons();
    });
  }
});
