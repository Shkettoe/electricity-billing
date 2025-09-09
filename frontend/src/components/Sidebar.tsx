import { NavLink } from "react-router-dom";

export default function Sidebar() {
  return (
    <aside
      style={{
        position: "fixed",
        inset: "0 auto 0 0",
        width: 220,
        background: "#111827",
        color: "#e5e7eb",
        padding: 16,
        display: "flex",
        flexDirection: "column",
        gap: 8,
      }}
    >
      <div style={{ fontWeight: 700, marginBottom: 12 }}>Elektro obračun</div>
      <NavLink to="/customers" style={linkStyle} end>
        Stranke
      </NavLink>
      <NavLink to="/bills" style={linkStyle}>
        Računi
      </NavLink>
      <NavLink to="/upload" style={linkStyle}>
        Naloži dokument
      </NavLink>
      <NavLink to="/create-bill" style={linkStyle}>
        Ustvari / izdaj račun
      </NavLink>
    </aside>
  );
}

const linkStyle = ({ isActive }: { isActive: boolean }) => ({
  padding: "8px 10px",
  borderRadius: 6,
  color: isActive ? "#111827" : "#e5e7eb",
  background: isActive ? "#93c5fd" : "transparent",
  textDecoration: "none",
  fontWeight: 500,
});
