document.querySelectorAll("[data-calc]").forEach(function (box) {
  var cur = "£";
  function fmt(x) {
    if (!isFinite(x) || x < 0) return "–";
    return x >= 0.995 ? cur + x.toLocaleString("en-GB", { minimumFractionDigits: 2, maximumFractionDigits: 2 })
                      : (x * 100).toFixed(1) + "p";
  }
  function val(n) { return parseFloat(box.querySelector('[name="' + n + '"]').value); }
  function run() {
    var hour = (val("watts") / 1000) * val("price");
    var day = hour * val("hours");
    var out = { hour: hour, day: day, month: day * 30.4, year: day * 365 };
    Object.keys(out).forEach(function (k) { box.querySelector('[data-out="' + k + '"]').textContent = fmt(out[k]); });
  }
  box.addEventListener("input", run);
  run();
});
document.querySelectorAll("[data-pick]").forEach(function (sel, i) {
  var calc = sel.closest(".side").querySelector("[data-calc]");
  sel.selectedIndex = i === 0 ? 0 : Math.min(1, sel.options.length - 1);
  function apply() {
    var v = sel.value.split("|");
    calc.querySelector('[name="watts"]').value = v[0];
    calc.querySelector('[name="hours"]').value = v[1];
    calc.dispatchEvent(new Event("input"));
  }
  sel.addEventListener("change", apply);
  apply();
});
