import { useEffect, useState } from "react";
import { apiFetch } from "../lib/api";

type Customer = { id: number; name: string };
type Document = { id: number; filename: string };

export default function CreateBill() {
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [documents, setDocuments] = useState<Document[]>([]);
  const [customerId, setCustomerId] = useState<number | "">("");
  const [documentId, setDocumentId] = useState<number | "">("");
  const [equipmentNumber, setEquipmentNumber] = useState<string>("");
  const [created, setCreated] = useState<{
    id: number;
    amount: number;
    equipment_number: string;
  } | null>(null);
  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);

  useEffect(() => {
    (async () => {
      try {
        const [cRes, dRes] = await Promise.all([
          apiFetch("/customers/"),
          apiFetch("/documents/"),
        ]);
        const [cData, dData] = await Promise.all([cRes.json(), dRes.json()]);
        setCustomers(cData);
        setDocuments(dData);
      } finally {
        setInitialLoading(false);
      }
    })();
  }, []);

  const createBill = async () => {
    if (!customerId || !documentId) return;
    setLoading(true);
    const res = await apiFetch("/bills/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        customer_id: customerId,
        document_id: documentId,
        equipment_number: equipmentNumber,
      }),
    });
    const data = await res.json();
    setCreated(data);
    setLoading(false);
  };

  const issueBill = async (billId: number) => {
    const res = await apiFetch(`/bills/${billId}/issue`, { method: "POST" });
    if (!res.ok) return;
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    window.open(url, "_blank");
  };

  return (
    <div>
      {initialLoading ? (
        <div>Nalaganje…</div>
      ) : (
        <>
          <h2>Ustvari račun</h2>
          <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
            <select
              value={customerId}
              onChange={(e) => setCustomerId(Number(e.target.value))}
            >
              <option value="">Izberi stranko</option>
              {customers.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
            <select
              value={documentId}
              onChange={(e) => setDocumentId(Number(e.target.value))}
            >
              <option value="">Izberi dokument</option>
              {documents.map((d) => (
                <option key={d.id} value={d.id}>
                  {d.filename}
                </option>
              ))}
            </select>
            <input
              type="text"
              placeholder="Številka merilnika"
              value={equipmentNumber}
              onChange={(e) => setEquipmentNumber(e.target.value)}
            />
            <button
              onClick={createBill}
              disabled={
                !customerId || !documentId || !equipmentNumber || loading
              }
            >
              {loading ? "Ustvarjam…" : "Ustvari račun"}
            </button>
          </div>

          {created && (
            <div style={{ marginTop: 16 }}>
              <div>
                Ustvarjen račun #{created.id} — znesek{" "}
                {created.amount?.toFixed?.(2) ?? created.amount}
              </div>
              <button onClick={() => issueBill(created.id)}>Izdaj PDF</button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
