import Papa from 'papaparse';
import { CSVRow } from '../types/index';

export function parseCSV(fileContent: string): CSVRow[] {
  return new Promise((resolve, reject) => {
    Papa.parse(fileContent, {
      header: true,
      skipEmptyLines: true,
      dynamicTyping: (field: string) => {
        // Dynamically convert numeric columns to numbers
        return field.startsWith('base_ang_vel') ||
               field.startsWith('projected_gravity') ||
               field.startsWith('commands') ||
               field.startsWith('dof_pos') ||
               field.startsWith('dof_vel') ||
               field.startsWith('dof_torque') ||
               field.startsWith('prev_actions');
      },
      complete: (results) => {
        resolve((results.data as CSVRow[]).filter(row => Object.keys(row).length > 0));
      },
      error: (error: { message: string }) => {
        reject(new Error(`CSV parse error: ${error.message}`));
      }
    });
  });
}

export function getCSVValue(row: CSVRow, columnName: string): number {
  const value = row[columnName];
  if (typeof value === 'number') return value;
  if (typeof value === 'string') {
    const parsed = parseFloat(value);
    return isNaN(parsed) ? 0 : parsed;
  }
  return 0;
}
