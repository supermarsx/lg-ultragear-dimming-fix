// Expose a labeled shortcut to the theme's existing search on the home page.
document.addEventListener("DOMContentLoaded", () => {
  const shortcut = document.getElementById("search-docs");
  const themeSearch = document.querySelector(".md-search__button");
  if (!(shortcut instanceof HTMLButtonElement) || !(themeSearch instanceof HTMLButtonElement)) return;
  shortcut.addEventListener("click", () => themeSearch.click());
  shortcut.hidden = false;
});
