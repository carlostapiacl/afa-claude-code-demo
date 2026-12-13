export type Invoice = { id: string; status: 'open' | 'paid'; issuedAt: string };
export async function listInvoices(): Promise<Invoice[]> { return []; }
