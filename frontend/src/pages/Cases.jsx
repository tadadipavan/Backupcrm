import { useEffect, useState } from 'react'
import api from '../services/api'

export default function Cases() {
  const [items, setItems] = useState([])
  const [selectedCase, setSelectedCase] = useState(null)
  const [showDetails, setShowDetails] = useState(false)
  const [loading, setLoading] = useState(false)
  const [searchTerm, setSearchTerm] = useState('')

  useEffect(() => {
    api.get('/api/cases').then(r => setItems(r.data.items || [])).catch(() => {})
  }, [])

  const handleViewDetails = async (caseItem) => {
    setLoading(true)
    try {
      const response = await api.get(`/api/cases/${caseItem.id}/details`)
      setSelectedCase(response.data)
      setShowDetails(true)
    } catch (error) {
      console.error('Error fetching case details:', error)
    } finally {
      setLoading(false)
    }
  }

  const downloadResume = async (caseItem) => {
    try {
      const response = await api.get(`/api/cases/${caseItem.id}/resume`)
      const { filename, data } = response.data
      
      // Convert hex string to blob
      const byteArray = new Uint8Array(data.match(/.{1,2}/g).map(byte => parseInt(byte, 16)))
      const blob = new Blob([byteArray], { type: 'application/pdf' })
      
      // Create download link
      const url = window.URL.createObjectURL(blob)
      const link = document.createElement('a')
      link.href = url
      link.download = filename || 'resume.pdf'
      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch (error) {
      console.error('Error downloading resume:', error)
      alert('Resume not available for this case')
    }
  }

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A'
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const filteredCases = items.filter(caseItem => {
    const searchLower = searchTerm.toLowerCase()
    return (
      caseItem.candidate?.name?.toLowerCase().includes(searchLower) ||
      caseItem.candidate?.email?.toLowerCase().includes(searchLower) ||
      caseItem.subject?.toLowerCase().includes(searchLower) ||
      caseItem.status?.toLowerCase().includes(searchLower)
    )
  })

  return (
    <div className="p-6">
      {/* Header */}
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-semibold">Cases</h2>
        <div className="flex items-center space-x-4">
          <input
            type="text"
            placeholder="Search cases..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
          />
          <span className="text-sm text-gray-500">
            {filteredCases.length} case{filteredCases.length !== 1 ? 's' : ''}
          </span>
        </div>
      </div>
      
      {/* Cases Grid */}
      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {filteredCases.map(caseItem => (
          <div key={caseItem.id} className="bg-white rounded-lg shadow-md border border-gray-200 p-6 hover:shadow-lg transition-shadow">
            {/* Case Header */}
            <div className="flex justify-between items-start mb-4">
              <div className="flex-1">
                <h3 className="font-semibold text-lg text-gray-900 mb-1">
                  {caseItem.candidate?.name || 'Unknown Candidate'}
                </h3>
                <div className="flex items-center gap-2 mb-2">
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                    caseItem.status === 'New' ? 'bg-blue-100 text-blue-800' :
                    caseItem.status === 'In Progress' ? 'bg-yellow-100 text-yellow-800' :
                    caseItem.status === 'Completed' ? 'bg-green-100 text-green-800' :
                    'bg-gray-100 text-gray-800'
                  }`}>
                    {caseItem.status}
                  </span>
                  {caseItem.priority && (
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      caseItem.priority === 'High' ? 'bg-red-100 text-red-800' :
                      caseItem.priority === 'Medium' ? 'bg-orange-100 text-orange-800' :
                      'bg-blue-100 text-blue-800'
                    }`}>
                      {caseItem.priority}
                    </span>
                  )}
                </div>
              </div>
              {/* Action Buttons */}
              <div className="flex gap-2 ml-4">
                {/* Eye Icon for Details */}
                <button
                  onClick={() => handleViewDetails(caseItem)}
                  disabled={loading}
                  className="p-2 text-blue-600 hover:text-blue-800 hover:bg-blue-50 rounded-md transition-colors"
                  title="View All Details"
                >
                  <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                  </svg>
                </button>
                {/* Resume Download Button */}
                {caseItem.candidate?.has_resume && (
                  <button
                    onClick={() => downloadResume(caseItem)}
                    className="p-2 text-green-600 hover:text-green-800 hover:bg-green-50 rounded-md transition-colors"
                    title="Download Resume"
                  >
                    <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                      <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 10v6m0 0l-3-3m3 3l3-3m2 8H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                  </button>
                )}
              </div>
            </div>
            {/* Candidate Information */}
            <div className="space-y-2 text-sm">
              <div><strong>Email:</strong> {caseItem.candidate?.email || 'No email'}</div>
              {caseItem.candidate?.phone && <div><strong>Phone:</strong> {caseItem.candidate.phone}</div>}
              {caseItem.candidate?.linkedin && (
                <div><strong>LinkedIn:</strong> <a href={caseItem.candidate.linkedin} target="_blank" rel="noopener noreferrer" className="text-blue-600 hover:text-blue-800">Profile</a></div>
              )}
              {caseItem.candidate?.referrer_name && (
                <div><strong>Referrer:</strong> {caseItem.candidate.referrer_name} {caseItem.candidate.referrer_email && <span className="text-gray-500">({caseItem.candidate.referrer_email})</span>}</div>
              )}
              <div><strong>Resume:</strong> {caseItem.candidate?.has_resume ? 'Available' : 'Not Available'}</div>
              <div><strong>Created:</strong> {formatDate(caseItem.created_datetime)}</div>
              {caseItem.updated_datetime !== caseItem.created_datetime && <div><strong>Updated:</strong> {formatDate(caseItem.updated_datetime)}</div>}
              {caseItem.handled_by && <div><strong>Handled by:</strong> {caseItem.handled_by}</div>}
            </div>
          </div>
        ))}
      </div>

      {filteredCases.length === 0 && (
        <div className="text-center py-12">
          <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 5H7a2 2 0 00-2 2v10a2 2 0 002 2h8a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
          </svg>
          <h3 className="mt-2 text-sm font-medium text-gray-900">No cases found</h3>
          <p className="mt-1 text-sm text-gray-500">
            {searchTerm ? 'Try adjusting your search terms' : 'Cases will appear here as they are created'}
          </p>
        </div>
      )}

      {/* Case Details Modal */}
      {showDetails && selectedCase && (
        <div className="fixed inset-0 bg-gray-600 bg-opacity-50 overflow-y-auto h-full w-full z-50">
          <div className="relative top-20 mx-auto p-5 border w-11/12 max-w-4xl shadow-lg rounded-md bg-white">
            {/* Modal Header */}
            <div className="flex justify-between items-center pb-4 border-b border-gray-200">
              <h3 className="text-lg font-semibold text-gray-900">
                Case Details - {selectedCase.candidate?.name || 'Unknown Candidate'}
              </h3>
              <button
                onClick={() => setShowDetails(false)}
                className="text-gray-400 hover:text-gray-600"
              >
                <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>

            {/* Modal Content */}
            <div className="mt-4 max-h-96 overflow-y-auto">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Candidate Information */}
                <div>
                  <h4 className="text-md font-semibold text-gray-900 mb-3">Candidate Information</h4>
                  <div className="space-y-2 text-sm">
                    <div><strong>Name:</strong> {selectedCase.candidate?.name || 'N/A'}</div>
                    <div><strong>Email:</strong> {selectedCase.candidate?.email || 'N/A'}</div>
                    <div><strong>Phone:</strong> {selectedCase.candidate?.phone || 'N/A'}</div>
                    <div><strong>Title:</strong> {selectedCase.candidate?.title || 'N/A'}</div>
                    <div><strong>Location:</strong> {selectedCase.candidate?.location || 'N/A'}</div>
                    <div><strong>Source:</strong> {selectedCase.candidate?.source || 'N/A'}</div>
                    {selectedCase.candidate?.linkedin && (
                      <div>
                        <strong>LinkedIn:</strong> 
                        <a href={selectedCase.candidate.linkedin} target="_blank" rel="noopener noreferrer" className="text-blue-600 hover:text-blue-800 ml-1">
                          View Profile
                        </a>
                      </div>
                    )}
                  </div>
                </div>

                {/* Case Information */}
                <div>
                  <h4 className="text-md font-semibold text-gray-900 mb-3">Case Information</h4>
                  <div className="space-y-2 text-sm">
                    <div><strong>Status:</strong> {selectedCase.status}</div>
                    <div><strong>Priority:</strong> {selectedCase.priority || 'N/A'}</div>
                    <div><strong>Subject:</strong> {selectedCase.subject || 'N/A'}</div>
                    <div><strong>Case Type:</strong> {selectedCase.case_type || 'N/A'}</div>
                    <div><strong>Created:</strong> {formatDate(selectedCase.created_at)}</div>
                    <div><strong>Updated:</strong> {formatDate(selectedCase.updated_at)}</div>
                  </div>
                </div>

                {/* Parsed Resume Data */}
                {selectedCase.parsed_data && (
                  <div className="md:col-span-2">
                    <h4 className="text-md font-semibold text-gray-900 mb-3">Resume Information</h4>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                      {/* Skills */}
                      {selectedCase.parsed_data.skills && selectedCase.parsed_data.skills.length > 0 && (
                        <div>
                          <strong>Skills:</strong>
                          <div className="flex flex-wrap gap-1 mt-1">
                            {selectedCase.parsed_data.skills.map((skill, index) => (
                              <span key={index} className="px-2 py-1 bg-blue-100 text-blue-800 text-xs rounded-full">
                                {skill}
                              </span>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Experience */}
                      {selectedCase.parsed_data.experience && selectedCase.parsed_data.experience.length > 0 && (
                        <div>
                          <strong>Experience:</strong>
                          <div className="mt-1 space-y-1">
                            {selectedCase.parsed_data.experience.map((exp, index) => (
                              <div key={index} className="text-xs">
                                <div className="font-medium">{exp.title} at {exp.company}</div>
                                <div className="text-gray-600">{exp.duration}</div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}

                      {/* Education */}
                      {selectedCase.parsed_data.education && selectedCase.parsed_data.education.length > 0 && (
                        <div>
                          <strong>Education:</strong>
                          <div className="mt-1 space-y-1">
                            {selectedCase.parsed_data.education.map((edu, index) => (
                              <div key={index} className="text-xs">
                                <div className="font-medium">{edu.degree}</div>
                                <div className="text-gray-600">{edu.institution} ({edu.year})</div>
                              </div>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                )}

                {/* Activity Logs */}
                {selectedCase.activity_logs && selectedCase.activity_logs.length > 0 && (
                  <div className="md:col-span-2">
                    <h4 className="text-md font-semibold text-gray-900 mb-3">Activity Logs</h4>
                    <div className="space-y-2 text-sm max-h-32 overflow-y-auto">
                      {selectedCase.activity_logs.map((log, index) => (
                        <div key={index} className="border-l-2 border-blue-200 pl-3">
                          <div className="font-medium">{log.action}</div>
                          <div className="text-gray-600">{formatDate(log.timestamp)}</div>
                          {log.details && <div className="text-gray-700">{log.details}</div>}
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Modal Footer */}
            <div className="flex justify-end space-x-3 pt-4 border-t border-gray-200">
              {selectedCase.has_resume && (
                <button
                  onClick={() => downloadResume(selectedCase)}
                  className="px-4 py-2 bg-green-600 text-white rounded-md hover:bg-green-700 transition-colors"
                >
                  Download Resume
                </button>
              )}
              <button
                onClick={() => setShowDetails(false)}
                className="px-4 py-2 bg-gray-500 text-white rounded-md hover:bg-gray-600 transition-colors"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
