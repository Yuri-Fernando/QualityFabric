import { expect, type APIResponse } from '@playwright/test';

export async function expectStatus(response: APIResponse, status: number) {
  expect(response.status(), await response.text()).toBe(status);
}

export async function expectJsonFields(response: APIResponse, fields: string[]) {
  const json: Record<string,unknown> = await response.json();
  for (const field of fields) expect(json, `missing ${field}`).toHaveProperty(field);
  return json;
}
