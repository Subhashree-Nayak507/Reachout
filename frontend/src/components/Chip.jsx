export function Chip({ children, tone }) {
  return <span className={"chip" + (tone ? " chip-" + tone : "")}>{children}</span>;
}

export function Chips({ items, tone }) {
  return (
    <span className="chips">
      {items.map((t) => (
        <Chip key={t} tone={tone}>{t}</Chip>
      ))}
    </span>
  );
}
