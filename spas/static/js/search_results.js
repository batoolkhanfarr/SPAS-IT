function toggleDetails(button) {
  const card = button.closest(".card");
  const shortAbstract = card.querySelector(".abstract-short");
  const fullAbstract = card.querySelector(".abstract-full");
  const details = card.querySelector(".card-details");

  const isVisible = fullAbstract.style.display === "block";

  if (isVisible) {
    fullAbstract.style.display = "none";
    details.style.display = "none";
    shortAbstract.style.display = "block";
    button.textContent = "More Info";
  } else {
    fullAbstract.style.display = "block";
    details.style.display = "block";
    shortAbstract.style.display = "none";
    button.textContent = "Less Info";
  }
}
