import { useEffect, useState } from "react";
import { apiFetch } from "../lib/api";

type Customer = {
  id: number;
  name: string;
  address: string;
};

export default function Customers() {
  const [items, setItems] = useState<Customer[]>([]);
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState("");
  const [address, setAddress] = useState("");
  const [saving, setSaving] = useState(false);
  const [editingId, setEditingId] = useState<number | null>(null);
  const [editName, setEditName] = useState("");
  const [editAddress, setEditAddress] = useState("");

  const load = async () => {
    setLoading(true);
    const res = await apiFetch("/customers/");
    const data = await res.json();
    setItems(data);
    setLoading(false);
  };

  useEffect(() => {
    load();
  }, []);

  const createCustomer = async () => {
    if (!name || !address) return;
    setSaving(true);
    const res = await apiFetch("/customers/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, address }),
    });
    if (res.ok) {
      setName("");
      setAddress("");
      await load();
    }
    setSaving(false);
  };

  const startEdit = (c: Customer) => {
    setEditingId(c.id);
    setEditName(c.name);
    setEditAddress(c.address);
  };

  const saveEdit = async () => {
    if (!editingId) return;
    const res = await apiFetch(`/customers/${editingId}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: editName, address: editAddress }),
    });
    if (res.ok) {
      setEditingId(null);
      await load();
    }
  };

  const cancelEdit = () => {
    setEditingId(null);
  };

  const removeCustomer = async (id: number) => {
    if (!confirm("Izbrišem stranko?")) return;
    const res = await apiFetch(`/customers/${id}`, { method: "DELETE" });
    if (res.ok) await load();
  };

  if (loading) return <div>Nalaganje strank…</div>;

  return (
    <div>
      <h2>Stranke</h2>

      <div style={{ display: "flex", gap: 8, marginBottom: 12 }}>
        <input
          placeholder="Ime"
          value={name}
          onChange={(e) => setName(e.target.value)}
        />
        <input
          placeholder="Naslov"
          value={address}
          onChange={(e) => setAddress(e.target.value)}
        />
        <button onClick={createCustomer} disabled={saving || !name || !address}>
          {saving ? "Shranjujem…" : "Dodaj"}
        </button>
      </div>

      <ul>
        {items.map((c) => (
          <li key={c.id} style={{ marginBottom: 8 }}>
            {editingId === c.id ? (
              <>
                <input
                  value={editName}
                  onChange={(e) => setEditName(e.target.value)}
                />
                <input
                  value={editAddress}
                  onChange={(e) => setEditAddress(e.target.value)}
                />
                <button onClick={saveEdit}>Shrani</button>
                <button onClick={cancelEdit}>Prekliči</button>
              </>
            ) : (
              <>
                <strong>{c.name}</strong> — {c.address}
                <button style={{ marginLeft: 8 }} onClick={() => startEdit(c)}>
                  Uredi
                </button>
                <button
                  style={{ marginLeft: 4 }}
                  onClick={() => removeCustomer(c.id)}
                >
                  Izbriši
                </button>
              </>
            )}
          </li>
        ))}
      </ul>
    </div>
  );
}
