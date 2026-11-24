/** Core helper produces unique synthetic identifiers; business schemas stay outside core. */
export function uniqueSyntheticEmail(prefix = 'qa') {
  const suffix = `${Date.now()}-${Math.random().toString(36).slice(2, 12)}`;
  return `${prefix}-${suffix}@example.test`;
}
