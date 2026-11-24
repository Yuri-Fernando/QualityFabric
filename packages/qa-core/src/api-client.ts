import type { APIRequestContext, APIResponse } from '@playwright/test';

/** Provider-neutral API client. Domain methods belong outside the reusable core. */
export class ApiClient {
  constructor(protected readonly request: APIRequestContext, protected readonly prefix = '') {}

  get(path: string): Promise<APIResponse> { return this.request.get(`${this.prefix}${path}`); }

  post(path: string, data: unknown, extraHeaders: Record<string,string> = {}): Promise<APIResponse> {
    return this.request.post(`${this.prefix}${path}`, { data, headers: extraHeaders });
  }

  put(path: string, data: unknown, extraHeaders: Record<string,string> = {}): Promise<APIResponse> {
    return this.request.put(`${this.prefix}${path}`, { data, headers: extraHeaders });
  }

  delete(path: string): Promise<APIResponse> { return this.request.delete(`${this.prefix}${path}`); }
}
