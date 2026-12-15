/* ClimateShield AI - Professional PDF Report Generator (jsPDF) */
(function () {
  "use strict";

  const INK = [12, 15, 20];
  const GOLD = [245, 185, 66];
  const PAPER = [245, 241, 232];
  const MUTED = [140, 152, 166];
  const LIGHT = [248, 241, 228];
  const LINE = [225, 230, 236];
  const LOW = [30, 158, 99];
  const MED = [185, 132, 43];
  const HIGH = [194, 59, 78];

  function rgb(doc, c) { doc.setTextColor(c[0], c[1], c[2]); }
  function fill(doc, c) { doc.setFillColor(c[0], c[1], c[2]); }
  function draw(doc, c) { doc.setDrawColor(c[0], c[1], c[2]); }

  function clean(el) {
    return (el ? el.innerText || el.textContent || "" : "").trim();
  }

  function buildReport() {
    if (typeof jspdf === "undefined" || !jspdf.jsPDF) {
      const m = document.getElementById("shareMsg");
      if (m) m.textContent = "PDF library still loading - try again shortly.";
      return;
    }

    try {
      const { jsPDF } = jspdf;
      const doc = new jsPDF({ unit: "pt", format: "a4" });
      const W = 595, M = 40, CW = W - M * 2;
      const riskRaw = clean(document.getElementById("risk")).replace(/ RISK/i, "").toLowerCase();
      const rc = riskRaw === "high" ? HIGH : riskRaw === "medium" ? MED : LOW;
      // Use the API's 0-100 severity, not the gauge, which may still be animating.
      const last = window.__csResult;
      const score = (last && last.risk_score != null)
        ? String(last.risk_score)
        : (clean(document.getElementById("gaugeNum")) || "0");
      const conf = clean(document.getElementById("conf")) || "";
      const reason = clean(document.getElementById("reasonText"));
      const stamp = new Date().toLocaleString();

      // ---------- HEADER ----------
      fill(doc, INK); doc.rect(0, 0, W, 132, "F");
      fill(doc, GOLD); doc.rect(0, 0, 5, 132, "F");
      doc.setFont("helvetica", "bold"); doc.setFontSize(8.5); rgb(doc, GOLD);
      doc.text("FIELD INTELLIGENCE   /   CLIMATE RISK REPORT", M, 36);
      doc.setFontSize(24); rgb(doc, PAPER);
      doc.text("ClimateShield AI", M, 72);
      doc.setFont("helvetica", "normal"); doc.setFontSize(9); rgb(doc, MUTED);
      doc.text("AI-Powered Climate Risk Prediction & Supply Chain Early Warning System", M, 94);
      doc.text("Carbon Crunchers  |  Mohit Yogesh Hedau & Pranavi Udatha  |  " + stamp, M, 112);

      // ---------- RISK CARD ----------
      fill(doc, LIGHT); doc.rect(M, 150, CW, 104, "F");
      fill(doc, rc); doc.rect(M, 150, 4, 104, "F");
      doc.setFont("helvetica", "bold"); doc.setFontSize(9); rgb(doc, MED);
      doc.text("PREDICTED RISK LEVEL", M + 18, 174);
      doc.setFontSize(27); rgb(doc, INK);
      doc.text(riskRaw.toUpperCase(), M + 18, 212);
      doc.setFont("helvetica", "normal"); doc.setFontSize(9); rgb(doc, MUTED);
      doc.text("Risk score  " + score + "/100", M + 18, 234);
      doc.text("Model confidence  " + conf, M + 200, 234);

      // ---------- INPUTS ----------
      let y = 286;
      doc.setFont("helvetica", "bold"); doc.setFontSize(12); rgb(doc, INK);
      doc.text("Input Parameters", M, y);
      y += 6; fill(doc, GOLD); doc.rect(M, y, 28, 2, "F"); y += 18;

      const ranges = ["temp", "hum", "rain", "wind", "co2"];
      const vals = {};
      ranges.forEach(id => { const el = document.getElementById(id); vals[id] = el ? el.value : ""; });
      const season = document.getElementById("season") ? document.getElementById("season").value : "";
      const region = document.getElementById("region") ? document.getElementById("region").value : "";
      const city = document.getElementById("city") ? document.getElementById("city").value : "";
      const rows = [
        ["City", city], ["Temperature", vals.temp + " °C"], ["Humidity", vals.hum + " %"],
        ["Rainfall", vals.rain + " mm"], ["Wind speed", vals.wind + " km/h"],
        ["CO2 level", vals.co2 + " ppm"], ["Season", season], ["Region", region]
      ];
      doc.setFontSize(9);
      rows.forEach((r, i) => {
        if (i % 2 === 0) { fill(doc, [250, 251, 253]); doc.rect(M, y - 12, CW, 20, "F"); }
        doc.setFont("helvetica", "normal"); rgb(doc, MUTED);
        doc.text(String(r[0]), M + 10, y + 2);
        doc.setFont("helvetica", "bold"); rgb(doc, INK);
        doc.text(String(r[1]), M + 180, y + 2);
        y += 20;
      });

      // ---------- WHY ----------
      y += 18;
      doc.setFont("helvetica", "bold"); doc.setFontSize(12); rgb(doc, INK);
      doc.text("Why this risk?", M, y);
      y += 6; fill(doc, GOLD); doc.rect(M, y, 28, 2, "F"); y += 18;
      doc.setFont("helvetica", "normal"); doc.setFontSize(9); rgb(doc, [80, 90, 100]);
      const whyLines = doc.splitTextToSize(reason || "Based on the model analysis of all seven indicators.", CW - 20);
      doc.text(whyLines, M, y);
      y += whyLines.length * 13 + 12;

      // ---------- ACTIONS ----------
      doc.setFont("helvetica", "bold"); doc.setFontSize(12); rgb(doc, INK);
      doc.text("Recommended supply-chain actions", M, y);
      y += 6; fill(doc, GOLD); doc.rect(M, y, 28, 2, "F"); y += 18;

      const actionEls = document.querySelectorAll("#actionGrid > div");
      actionEls.forEach((el, idx) => {
        // strip the leading "01" style index that exists in the HTML card
        let t = clean(el).replace(/^\d{2}\s*/, "").replace(/^0?\d\s*/, "");
        fill(doc, LIGHT); doc.rect(M, y - 13, CW, 20, "F");
        doc.setFont("helvetica", "bold"); doc.setFontSize(8); rgb(doc, GOLD);
        doc.text(String(idx + 1).padStart(2, "0"), M + 10, y);
        doc.setFont("helvetica", "normal"); doc.setFontSize(9); rgb(doc, [70, 82, 96]);
        doc.text(doc.splitTextToSize(t, CW - 55)[0].slice(0, 85), M + 38, y);
        y += 22;
      });

      // ---------- WHAT-IF ----------
      y += 12;
      doc.setFont("helvetica", "bold"); doc.setFontSize(12); rgb(doc, INK);
      doc.text("What-if scenarios (temperature)", M, y);
      y += 6; fill(doc, GOLD); doc.rect(M, y, 28, 2, "F"); y += 18;

      const scenarioEls = document.querySelectorAll("#scenarioGrid > div");
      scenarioEls.forEach(el => {
        let t = clean(el).split("\n").join("   |   ").slice(0, 95);
        doc.setFont("helvetica", "normal"); doc.setFontSize(8.5); rgb(doc, [70, 82, 96]);
        doc.text(t, M + 10, y);
        y += 15;
      });

      // ---------- FOOTER ----------
      draw(doc, LINE); doc.line(M, 762, W - M, 762);
      doc.setFont("helvetica", "normal"); doc.setFontSize(7); rgb(doc, MUTED);
      doc.text("Data: 18,270 real records - Open-Meteo (CC BY 4.0) + Kaggle Indian Climate Dataset (CC BY 4.0).", M, 778);
      doc.text("Risk labels are transparent rules on observed weather. No real-world disruption outcomes or carbon savings claimed.", M, 790);
      doc.setFont("helvetica", "bold"); rgb(doc, GOLD); doc.setFontSize(8);
      doc.text("climateshield-ai-app.vercel.app", M, 812);
      doc.text("github.com/mohit20678/ClimateShield-AI", W - M, 812, { align: "right" });

      doc.save("ClimateShield_AI_Risk_Report.pdf");
      const msg = document.getElementById("shareMsg");
      if (msg) msg.textContent = "PDF report downloaded successfully.";
    } catch (e) {
      const msg = document.getElementById("shareMsg");
      if (msg) msg.textContent = "PDF generation failed: " + e.message;
    }
  }

  window.exportClimateReport = buildReport;
})();
