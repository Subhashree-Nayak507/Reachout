import { STATUS_LABELS } from "../api.js";

export default function StatusBadge({ status }) {
  if (!status) return null;
  return <span className={"status status-" + status}>{STATUS_LABELS[status]}</span>;
}
