'use client';

import { useState, useEffect } from 'react';
import { api } from '@/lib/api';

interface Document {
  id: string;
  title: string;
  filename: string;
  size: number;
  uploadedAt: Date;
  status: 'processing' | 'indexed' | 'error';
  type: string;
  uploadedBy: string;
}

interface DocumentFilters {
  status?: string;
  type?: string;
  search?: string;
}

export function DocumentManager() {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [filters, setFilters] = useState<DocumentFilters>({});
  const [selectedDocuments, setSelectedDocuments] = useState<string[]>([]);

  useEffect(() => {
    fetchDocuments();
  }, [filters]);

  const fetchDocuments = async () => {
    try {
      setLoading(true);
      // TODO: Replace with actual API call
      // const response = await api.get('/admin/documents', { params: filters });
      
      // Mock data for demonstration
      setTimeout(() => {
        setDocuments([
          {
            id: '1',
            title: 'Contract Law Precedents 2024',
            filename: 'contract-law-precedents-2024.pdf',
            size: 2456789,
            uploadedAt: new Date('2024-01-15'),
            status: 'indexed',
            type: 'pdf',
            uploadedBy: 'admin@firm.com'
          },
          {
            id: '2',
            title: 'Employment Law Guidelines',
            filename: 'employment-guidelines.docx',
            size: 1234567,
            uploadedAt: new Date('2024-01-14'),
            status: 'processing',
            type: 'docx',
            uploadedBy: 'legal@firm.com'
          },
          {
            id: '3',
            title: 'Corporate Governance Manual',
            filename: 'corporate-governance.pdf',
            size: 3456789,
            uploadedAt: new Date('2024-01-13'),
            status: 'indexed',
            type: 'pdf',
            uploadedBy: 'admin@firm.com'
          },
          {
            id: '4',
            title: 'Tax Code Updates 2024',
            filename: 'tax-code-updates.pdf',
            size: 987654,
            uploadedAt: new Date('2024-01-12'),
            status: 'error',
            type: 'pdf',
            uploadedBy: 'tax@firm.com'
          }
        ]);
        setLoading(false);
      }, 1000);
    } catch (error) {
      console.error('Error fetching documents:', error);
      setLoading(false);
    }
  };

  const handleFileUpload = async (event: React.ChangeEvent<HTMLInputElement>) => {
    const files = event.target.files;
    if (!files || files.length === 0) return;

    try {
      setUploading(true);
      
      for (const file of Array.from(files)) {
        // TODO: Replace with actual upload logic
        console.log('Uploading file:', file.name);
        
        // Mock upload
        await new Promise(resolve => setTimeout(resolve, 2000));
        
        // Add to documents list
        const newDocument: Document = {
          id: Date.now().toString(),
          title: file.name.replace(/\.[^/.]+$/, ""),
          filename: file.name,
          size: file.size,
          uploadedAt: new Date(),
          status: 'processing',
          type: file.name.split('.').pop() || 'unknown',
          uploadedBy: 'current-user@firm.com'
        };
        
        setDocuments(prev => [newDocument, ...prev]);
      }
    } catch (error) {
      console.error('Error uploading files:', error);
    } finally {
      setUploading(false);
      event.target.value = '';
    }
  };

  const handleDeleteSelected = async () => {
    if (selectedDocuments.length === 0) return;
    
    try {
      // TODO: Replace with actual API call
      // await api.delete('/admin/documents', { data: { ids: selectedDocuments } });
      
      setDocuments(prev => 
        prev.filter(doc => !selectedDocuments.includes(doc.id))
      );
      setSelectedDocuments([]);
    } catch (error) {
      console.error('Error deleting documents:', error);
    }
  };

  const handleReindex = async (documentId: string) => {
    try {
      // TODO: Replace with actual API call
      // await api.post(`/admin/documents/${documentId}/reindex`);
      
      setDocuments(prev =>
        prev.map(doc =>
          doc.id === documentId
            ? { ...doc, status: 'processing' as const }
            : doc
        )
      );
    } catch (error) {
      console.error('Error reindexing document:', error);
    }
  };

  const formatFileSize = (bytes: number): string => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const getStatusBadge = (status: string) => {
    const statusConfig = {
      processing: { color: 'bg-yellow-100 text-yellow-800', text: 'Processing' },
      indexed: { color: 'bg-green-100 text-green-800', text: 'Indexed' },
      error: { color: 'bg-red-100 text-red-800', text: 'Error' }
    };
    
    const config = statusConfig[status as keyof typeof statusConfig] || statusConfig.error;
    
    return (
      <span className={`px-2 py-1 rounded-full text-xs font-medium ${config.color}`}>
        {config.text}
      </span>
    );
  };

  const filteredDocuments = documents.filter(doc => {
    if (filters.status && doc.status !== filters.status) return false;
    if (filters.type && doc.type !== filters.type) return false;
    if (filters.search && !doc.title.toLowerCase().includes(filters.search.toLowerCase()) &&
        !doc.filename.toLowerCase().includes(filters.search.toLowerCase())) return false;
    return true;
  });

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="legal-heading-lg text-legal-primary">Document Manager</h1>
          <p className="legal-body-sm text-gray-600 mt-1">
            Upload and manage legal documents for the knowledge base
          </p>
        </div>
        
        <div className="flex items-center space-x-3">
          <input
            type="file"
            id="file-upload"
            multiple
            accept=".pdf,.docx,.doc,.txt"
            onChange={handleFileUpload}
            className="hidden"
          />
          <label
            htmlFor="file-upload"
            className={`btn-primary flex items-center space-x-2 ${uploading ? 'opacity-50 cursor-not-allowed' : ''}`}
          >
            <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
            </svg>
            <span>{uploading ? 'Uploading...' : 'Upload Files'}</span>
          </label>
          
          {selectedDocuments.length > 0 && (
            <button
              onClick={handleDeleteSelected}
              className="btn-secondary text-red-600 hover:bg-red-50"
            >
              Delete Selected ({selectedDocuments.length})
            </button>
          )}
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white p-4 rounded-lg border space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div>
            <label className="legal-caption-sm text-gray-700 mb-1 block">Search</label>
            <input
              type="text"
              placeholder="Search documents..."
              value={filters.search || ''}
              onChange={(e) => setFilters(prev => ({ ...prev, search: e.target.value }))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-legal-primary focus:border-transparent"
            />
          </div>
          
          <div>
            <label className="legal-caption-sm text-gray-700 mb-1 block">Status</label>
            <select
              value={filters.status || ''}
              onChange={(e) => setFilters(prev => ({ ...prev, status: e.target.value || undefined }))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-legal-primary focus:border-transparent"
            >
              <option value="">All Statuses</option>
              <option value="processing">Processing</option>
              <option value="indexed">Indexed</option>
              <option value="error">Error</option>
            </select>
          </div>
          
          <div>
            <label className="legal-caption-sm text-gray-700 mb-1 block">Type</label>
            <select
              value={filters.type || ''}
              onChange={(e) => setFilters(prev => ({ ...prev, type: e.target.value || undefined }))}
              className="w-full px-3 py-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-legal-primary focus:border-transparent"
            >
              <option value="">All Types</option>
              <option value="pdf">PDF</option>
              <option value="docx">DOCX</option>
              <option value="doc">DOC</option>
              <option value="txt">TXT</option>
            </select>
          </div>
          
          <div className="flex items-end">
            <button
              onClick={() => setFilters({})}
              className="btn-secondary w-full"
            >
              Clear Filters
            </button>
          </div>
        </div>
      </div>

      {/* Documents Table */}
      <div className="bg-white rounded-lg border">
        {loading ? (
          <div className="p-8 text-center">
            <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-legal-primary mx-auto mb-4"></div>
            <p className="legal-body-sm text-gray-500">Loading documents...</p>
          </div>
        ) : filteredDocuments.length === 0 ? (
          <div className="p-8 text-center">
            <p className="legal-body-sm text-gray-500">No documents found</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left">
                    <input
                      type="checkbox"
                      checked={selectedDocuments.length === filteredDocuments.length}
                      onChange={(e) => {
                        if (e.target.checked) {
                          setSelectedDocuments(filteredDocuments.map(doc => doc.id));
                        } else {
                          setSelectedDocuments([]);
                        }
                      }}
                      className="rounded border-gray-300 text-legal-primary focus:ring-legal-primary"
                    />
                  </th>
                  <th className="px-6 py-3 text-left legal-caption-sm font-medium text-gray-500 uppercase tracking-wider">
                    Document
                  </th>
                  <th className="px-6 py-3 text-left legal-caption-sm font-medium text-gray-500 uppercase tracking-wider">
                    Size
                  </th>
                  <th className="px-6 py-3 text-left legal-caption-sm font-medium text-gray-500 uppercase tracking-wider">
                    Status
                  </th>
                  <th className="px-6 py-3 text-left legal-caption-sm font-medium text-gray-500 uppercase tracking-wider">
                    Uploaded
                  </th>
                  <th className="px-6 py-3 text-left legal-caption-sm font-medium text-gray-500 uppercase tracking-wider">
                    Actions
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {filteredDocuments.map((document) => (
                  <tr key={document.id} className="hover:bg-gray-50">
                    <td className="px-6 py-4">
                      <input
                        type="checkbox"
                        checked={selectedDocuments.includes(document.id)}
                        onChange={(e) => {
                          if (e.target.checked) {
                            setSelectedDocuments(prev => [...prev, document.id]);
                          } else {
                            setSelectedDocuments(prev => prev.filter(id => id !== document.id));
                          }
                        }}
                        className="rounded border-gray-300 text-legal-primary focus:ring-legal-primary"
                      />
                    </td>
                    <td className="px-6 py-4">
                      <div>
                        <div className="legal-body-sm font-medium text-gray-900">
                          {document.title}
                        </div>
                        <div className="legal-caption-sm text-gray-500">
                          {document.filename}
                        </div>
                      </div>
                    </td>
                    <td className="px-6 py-4 legal-body-sm text-gray-900">
                      {formatFileSize(document.size)}
                    </td>
                    <td className="px-6 py-4">
                      {getStatusBadge(document.status)}
                    </td>
                    <td className="px-6 py-4">
                      <div className="legal-body-sm text-gray-900">
                        {document.uploadedAt.toLocaleDateString()}
                      </div>
                      <div className="legal-caption-sm text-gray-500">
                        by {document.uploadedBy}
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex items-center space-x-2">
                        {document.status === 'error' && (
                          <button
                            onClick={() => handleReindex(document.id)}
                            className="text-blue-600 hover:text-blue-900 legal-caption-sm"
                          >
                            Reindex
                          </button>
                        )}
                        <button className="text-red-600 hover:text-red-900 legal-caption-sm">
                          Delete
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
