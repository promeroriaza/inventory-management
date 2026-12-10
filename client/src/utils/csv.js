// Small, dependency-free CSV helpers (RFC 4180 style quoting, Excel-friendly output).

// Excel (and other spreadsheets) interpret cells starting with these characters as formulas.
// Prefixing a single quote makes them inert text (OWASP "CSV injection" guidance).
const FORMULA_TRIGGER = /^[=+\-@\t\r]/

const escapeCell = (value) => {
  if (value === null || value === undefined) return ''

  // Numbers are emitted raw so they stay machine-readable (and a negative number is not
  // mistaken for a formula below, because the guard only applies to strings).
  if (typeof value === 'number') return Number.isFinite(value) ? String(value) : ''

  let text = String(value)
  if (FORMULA_TRIGGER.test(text)) text = `'${text}`

  // Quote when the field contains a delimiter, quote or line break; double embedded quotes.
  if (/[",\r\n]/.test(text)) text = `"${text.replace(/"/g, '""')}"`
  return text
}

/**
 * Serialise a header row and data rows to CSV text.
 * @param {string[]} headers
 * @param {Array<Array<string|number|null|undefined>>} rows
 * @returns {string} CRLF-separated CSV (no BOM; see downloadCsv)
 */
export function toCsv(headers, rows) {
  return [headers, ...rows].map((row) => row.map(escapeCell).join(',')).join('\r\n')
}

/**
 * Trigger a browser download of CSV text.
 * A UTF-8 BOM is prepended because Excel otherwise guesses a legacy code page and garbles
 * non-ASCII text such as Japanese.
 */
export function downloadCsv(filename, csvText) {
  const blob = new Blob(['﻿', csvText], { type: 'text/csv;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}
