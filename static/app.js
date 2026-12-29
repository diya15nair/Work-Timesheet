// Live date and time (replaces update_clock).
function updateClock() {
    const now = new Date();
    const date = now.toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" });
    document.getElementById("clock").textContent = date + "  ||  " + now.toLocaleTimeString("en-US");
}
updateClock();
setInterval(updateClock, 1000);
