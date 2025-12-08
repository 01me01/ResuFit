// components/ScorePie.js
import React from "react";
import { PieChart } from "react-minimal-pie-chart";

export default function ScorePie({ value, label }) {
  return (
    <div className="score-pie">
      <PieChart
        data={[
          { title: "Score", value: value, color: "#2563eb" },
          { title: "Remaining", value: 100 - value, color: "#e5e7eb" },
        ]}
        lineWidth={18}
        rounded
        animate
        label={() => `${value}%`}
        labelStyle={{
          fontSize: "18px",
          fontWeight: "bold",
          fill: "#111",
        }}
        labelPosition={0}
        style={{ height: "110px" }}
      />

      <div className="score-label">{label}</div>
    </div>
  );
}
