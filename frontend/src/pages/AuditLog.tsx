import { useQuery } from 'react-query'
import { getAuditLog } from '../services/api'
import { format } from 'date-fns'
import { Download, Search } from 'lucide-react'

export default function AuditLog() {
  const { data: logs, isLoading } = useQuery('auditLog', () => getAuditLog())

  return (
    <div className="space-y-6">
      <div className="card">
        <h2 className="text-2xl font-semibold mb-6">Audit Log</h2>

        {/* Filters */}
        <div className="flex gap-4 mb-6">
          <select className="px-4 py-2 border border-gray-300 rounded-md">
            <option>All Users</option>
          </select>
          <select className="px-4 py-2 border border-gray-300 rounded-md">
            <option>All Actions</option>
          </select>
          <select className="px-4 py-2 border border-gray-300 rounded-md">
            <option>Last 7 Days</option>
          </select>
          <button className="btn btn-secondary ml-auto">
            <Download className="w-4 h-4" />
            Export Report
          </button>
        </div>

        {/* Table */}
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-200">
              <tr>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Timestamp
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  User
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Action
                </th>
                <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase">
                  Data Hash
                </th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {isLoading ? (
                <tr>
                  <td colSpan={4} className="px-4 py-8 text-center text-gray-500">
                    Loading...
                  </td>
                </tr>
              ) : logs && logs.length > 0 ? (
                logs.map((log, idx) => (
                  <tr key={idx} className="hover:bg-gray-50">
                    <td className="px-4 py-3 text-sm">
                      {format(new Date(log.timestamp), 'MMM dd, yyyy HH:mm')}
                    </td>
                    <td className="px-4 py-3 text-sm">{log.user_id}</td>
                    <td className="px-4 py-3 text-sm">
                      <span className="badge badge-success">{log.action}</span>
                    </td>
                    <td className="px-4 py-3 text-sm font-mono text-xs">
                      {log.data_hash.substring(0, 16)}...
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan={4} className="px-4 py-8 text-center text-gray-500">
                    No audit logs found
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
