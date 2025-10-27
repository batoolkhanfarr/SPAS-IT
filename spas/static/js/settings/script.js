const oldPassword = document.getElementById("oldPassword");
const newPassword1 = document.getElementById("newPassword1");
const newPassword2 = document.getElementById("newPassword2");

const pwLength = document.getElementById("8char");
const pwUpper = document.getElementById("ucase");
const pwLower = document.getElementById("lcase");
const pwNumber = document.getElementById("num");
const pwMatch = document.getElementById("pwmatch");

// لما المستخدم يكتب في كلمة السر القديمة
oldPassword.addEventListener("input", function () {
  const oldVal = oldPassword.value.trim();
  newPassword1.disabled = oldVal === "";
  newPassword2.disabled = oldVal === "";
});

// لما المستخدم يكتب في كلمة السر الجديدة أو التأكيد
function checkPasswords() {
  const pw1 = newPassword1.value;
  const pw2 = newPassword2.value;

  // تحقق من الشروط
  pwLength.className = pw1.length >= 8 ? "text-success" : "text-danger";
  pwUpper.className = /[A-Z]/.test(pw1) ? "text-success" : "text-danger";
  pwLower.className = /[a-z]/.test(pw1) ? "text-success" : "text-danger";
  pwNumber.className = /[0-9]/.test(pw1) ? "text-success" : "text-danger";
  pwMatch.className =
    pw1 === pw2 && pw1 !== "" ? "text-success" : "text-danger";
}

newPassword1.addEventListener("input", checkPasswords);
newPassword2.addEventListener("input", checkPasswords);
