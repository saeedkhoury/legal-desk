export type Doc = {
  doc_id: string;
  doc_name: string;
  version: number;
  signed: boolean;
};
export type Citation = Doc & { chunk_id?: string };
export type PanelInfo = {
  title: string;
  doc?: unknown;
  answer?: unknown;
  loading?: boolean;
  retry?: () => void;
  highlight?: string;
};
export type Health = { is_stub: boolean; mode: string };
export type Sources = {
  status: string;
  notice: string | null;
  recovery_steps: string[];
};
export type Glass = { refresh: () => void; dispose: () => void };
declare global {
  interface Window {
    mountDeskGlass: () => Glass;
  }
}
