import { BrowserRouter, Route, Routes } from "react-router-dom";
import "./App.css";
import Customers from "./pages/Customers";
import Bills from "./pages/Bills";
import Upload from "./pages/Upload";
import CreateBill from "./pages/CreateBill";
import Sidebar from "./components/Sidebar";

function App() {
  return (
    <BrowserRouter>
      <div style={{ display: "flex" }}>
        <Sidebar />
        <main style={{ marginLeft: 220, padding: 16, width: "100%" }}>
          <Routes>
            <Route path="/" element={<Customers />} />
            <Route path="/customers" element={<Customers />} />
            <Route path="/bills" element={<Bills />} />
            <Route path="/upload" element={<Upload />} />
            <Route path="/create-bill" element={<CreateBill />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}

export default App;
