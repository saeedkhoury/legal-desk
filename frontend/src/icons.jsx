const paths = {
  logo: "M2 7 12 2 22 7 12 12Z M2 12 12 17 22 12 M2 17 12 22 22 17",
  folder:
    "M2 7V5a2 2 0 0 1 2-2h5l3 3h8a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V7Zm0 2h20",
  chat: "M5 18 3 22l6-1.7a10 9 0 1 0-4-2.3Z",
  doc: "M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z M14 2v6h6 M8 12h8 M8 16h6",
  globe:
    "M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0M2 12h20M12 2c-6 4-6 16 0 20 6-4 6-16 0-20Z",
  calendar:
    "M5 5h14a2 2 0 0 1 2 2v13a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2M3 10h18M8 2v5M16 2v5",
  panel:
    "M4 3h16a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2M14 3v18",
  left: "m15 5-7 7 7 7",
  right: "m9 5 7 7-7 7",
  chev: "m12 6-6 6 6 6m6-12-6 6 6 6",
  up: "M12 21V3m-7 7 7-7 7 7",
  close: "M6 6l12 12M6 18 18 6",
  tick: "m4 12 5 5L20 6",
  history: "M4 10a8 8 0 1 1 2 8M4 4v6h6",
  search: "M18 10a8 8 0 1 1-16 0 8 8 0 0 1 16 0M16 16l6 6",
  reset: "M4 10a8 8 0 1 1 2 8M4 4v6h6",
};
export function Icon({ name }) {
  return (
    <svg aria-hidden="true" viewBox="0 0 24 24">
      <path d={paths[name]} />
    </svg>
  );
}
