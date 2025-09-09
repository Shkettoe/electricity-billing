import { useEffect, useState } from "react";
import { apiFetch } from "../lib/api";

function formatGmtPlus2(iso: string) {
  // Europe/Ljubljana is GMT+1/+2 (DST). For fixed +02:00 display, use Intl with timeZone 'Europe/Ljubljana'.
  return new Intl.DateTimeFormat("sl-SI", {
    timeZone: "Europe/Ljubljana",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  }).format(new Date(iso));
}

type Bill = {
  id: number;
  customer_id: number;
  document_id: number;
  amount: number;
  status: string;
  from_date: string;
  to_date: string;
};

export default function Bills() {
  const [items, setItems] = useState<Bill[]>([]);
  const [loading, setLoading] = useState(true);
  const [issuingId, setIssuingId] = useState<number | null>(null);

  useEffect(() => {
    (async () => {
      setLoading(true);
      const res = await apiFetch("/bills/");
      const data = await res.json();
      setItems(data);
      setLoading(false);
    })();
  }, []);

  if (loading) return <div>Nalaganje računov…</div>;

  const issuePdf = async (billId: number) => {
    try {
      setIssuingId(billId);
      const res = await apiFetch(`/bills/${billId}/issue`, { method: "POST" });
      if (!res.ok) throw new Error(`Failed: ${res.status}`);
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      window.open(url, "_blank");
    } finally {
      setIssuingId(null);
    }
  };

  return (
    <div>
      <h2>Računi</h2>
      <table>
        <thead>
          <tr>
            <th>ID</th>
            <th>Stranka</th>
            <th>Dokument</th>
            <th>Znesek</th>
            <th>Status</th>
            <th>Obdobje (GMT+2)</th>
            <th>Dejanja</th>
          </tr>
        </thead>
        <tbody>
          {items.map((b) => (
            <tr key={b.id}>
              <td>{b.id}</td>
              <td>{b.customer_id}</td>
              <td>{b.document_id}</td>
              <td>{b.amount.toFixed(2)}</td>
              <td>{b.status}</td>
              <td>
                {formatGmtPlus2(b.from_date)} → {formatGmtPlus2(b.to_date)}
              </td>
              <td>
                <button
                  onClick={() => issuePdf(b.id)}
                  disabled={issuingId === b.id}
                >
                  {issuingId === b.id ? "Izdajam…" : "Izdaj PDF"}
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
