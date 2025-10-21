import React, { useState, useEffect, useContext, useRef } from 'react';
import { Brain, Upload, FileText, Trash2, LogOut, BarChart3, MessageSquare, Search } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { toast } from 'sonner';
import axios from 'axios';
import { API, AuthContext } from '@/App';
import { ScrollArea } from '@/components/ui/scroll-area';
import { useTranslation } from 'react-i18next';
import LanguageSwitcher from '@/components/LanguageSwitcher';

export default function Dashboard() {
  const { t } = useTranslation();
  const { user, logout } = useContext(AuthContext);
  const [documents, setDocuments] = useState([]);
  const [queries, setQueries] = useState([]);
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [query, setQuery] = useState('');
  const [queryResponse, setQueryResponse] = useState(null);
  const fileInputRef = useRef(null);

  const token = localStorage.getItem('token');
  const axiosConfig = {
    headers: { Authorization: `Bearer ${token}` }
  };

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [docsRes, queriesRes, statsRes] = await Promise.all([
        axios.get(`${API}/documents`, axiosConfig),
        axios.get(`${API}/queries`, axiosConfig),
        axios.get(`${API}/stats`, axiosConfig)
      ]);
      setDocuments(docsRes.data);
      setQueries(queriesRes.data);
      setStats(statsRes.data);
    } catch (error) {
      toast.error(t('loadDataFailed'));
    }
  };

  const handleFileUpload = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    setUploading(true);
    try {
      await axios.post(`${API}/documents/upload`, formData, {
        headers: {
          ...axiosConfig.headers,
          'Content-Type': 'multipart/form-data'
        }
      });
      toast.success(t('documentUploaded'));
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.detail || t('uploadFailed'));
    } finally {
      setUploading(false);
      if (fileInputRef.current) fileInputRef.current.value = '';
    }
  };

  const handleDeleteDocument = async (docId) => {
    try {
      await axios.delete(`${API}/documents/${docId}`, axiosConfig);
      toast.success(t('documentDeleted'));
      loadData();
    } catch (error) {
      toast.error(t('deleteFailed'));
    }
  };

  const handleQuery = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setLoading(true);
    setQueryResponse(null);
    try {
      const response = await axios.post(`${API}/query`, { query }, axiosConfig);
      setQueryResponse(response.data);
      setQuery('');
      loadData();
    } catch (error) {
      toast.error(error.response?.data?.detail || t('queryFailed'));
    } finally {
      setLoading(false);
    }
  };

  const formatBytes = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div data-testid="dashboard" className="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-indigo-50">
      {/* Header */}
      <header className="bg-white/70 backdrop-blur-lg border-b border-slate-200/50">
        <div className="container mx-auto px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-blue-600 to-indigo-600 flex items-center justify-center">
              <Brain className="w-6 h-6 text-white" />
            </div>
            <span className="text-2xl font-bold bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">{t('appName')}</span>
          </div>
          <div className="flex items-center gap-4">
            <LanguageSwitcher />
            <span className="text-sm text-slate-600">{t('hi')}, <span className="font-semibold text-slate-900">{user?.name}</span></span>
            <Button data-testid="logout-btn" onClick={logout} variant="outline" size="sm" className="rounded-full">
              <LogOut className="w-4 h-4 mr-2" />
              {t('logout')}
            </Button>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-6 py-8">
        {/* Stats Cards */}
        {stats && (
          <div className="grid md:grid-cols-3 gap-6 mb-8">
            <Card className="bg-gradient-to-br from-blue-500 to-indigo-500 text-white border-0">
              <CardContent className="pt-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-blue-100 text-sm mb-1">{t('totalDocuments')}</p>
                    <p data-testid="stats-documents" className="text-3xl font-bold">{stats.documents}</p>
                  </div>
                  <FileText className="w-12 h-12 text-blue-200" />
                </div>
              </CardContent>
            </Card>
            <Card className="bg-gradient-to-br from-indigo-500 to-purple-500 text-white border-0">
              <CardContent className="pt-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-indigo-100 text-sm mb-1">{t('totalQueries')}</p>
                    <p data-testid="stats-queries" className="text-3xl font-bold">{stats.queries}</p>
                  </div>
                  <MessageSquare className="w-12 h-12 text-indigo-200" />
                </div>
              </CardContent>
            </Card>
            <Card className="bg-gradient-to-br from-purple-500 to-pink-500 text-white border-0">
              <CardContent className="pt-6">
                <div className="flex items-center justify-between">
                  <div>
                    <p className="text-purple-100 text-sm mb-1">{t('storageUsed')}</p>
                    <p data-testid="stats-storage" className="text-3xl font-bold">{formatBytes(stats.storage_used)}</p>
                  </div>
                  <BarChart3 className="w-12 h-12 text-purple-200" />
                </div>
              </CardContent>
            </Card>
          </div>
        )}

        {/* Main Content */}
        <Tabs defaultValue="query" className="space-y-6">
          <TabsList className="bg-white/60 backdrop-blur-sm border border-slate-200">
            <TabsTrigger data-testid="tab-query" value="query"><Search className="w-4 h-4 mr-2" />{t('query')}</TabsTrigger>
            <TabsTrigger data-testid="tab-documents" value="documents"><FileText className="w-4 h-4 mr-2" />{t('documents')}</TabsTrigger>
            <TabsTrigger data-testid="tab-history" value="history"><MessageSquare className="w-4 h-4 mr-2" />{t('history')}</TabsTrigger>
          </TabsList>

          {/* Query Tab */}
          <TabsContent value="query" className="space-y-6">
            <Card className="bg-white/60 backdrop-blur-sm border-slate-200">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <Search className="w-5 h-5 text-blue-600" />
                  {t('askYourDocuments')}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <form data-testid="query-form" onSubmit={handleQuery} className="space-y-4">
                  <div className="flex gap-2">
                    <Input
                      data-testid="query-input"
                      placeholder={t('askQuestionPlaceholder')}
                      value={query}
                      onChange={(e) => setQuery(e.target.value)}
                      className="flex-1"
                      disabled={loading || documents.length === 0}
                    />
                    <Button data-testid="query-submit-btn" type="submit" disabled={loading || !query.trim() || documents.length === 0}>
                      {loading ? t('searching') : t('ask')}
                    </Button>
                  </div>
                  {documents.length === 0 && (
                    <p className="text-sm text-amber-600">{t('uploadFirst')}</p>
                  )}
                </form>

                {queryResponse && (
                  <div data-testid="query-response" className="mt-6 p-6 bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl border border-blue-200">
                    <p className="text-slate-800 leading-relaxed whitespace-pre-wrap">{queryResponse.response}</p>
                    {queryResponse.sources && queryResponse.sources.length > 0 && (
                      <div className="mt-4 pt-4 border-t border-blue-200">
                        <p className="text-sm font-semibold text-slate-700 mb-2">{t('sources')}:</p>
                        <div className="flex flex-wrap gap-2">
                          {queryResponse.sources.map((source, i) => (
                            <span key={i} className="text-xs px-3 py-1 bg-white rounded-full border border-blue-300 text-blue-700">
                              {source}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Documents Tab */}
          <TabsContent value="documents">
            <Card className="bg-white/60 backdrop-blur-sm border-slate-200">
              <CardHeader>
                <CardTitle className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <FileText className="w-5 h-5 text-blue-600" />
                    {t('myDocuments')}
                  </div>
                  <div>
                    <input
                      ref={fileInputRef}
                      type="file"
                      accept=".pdf,.docx,.txt"
                      onChange={handleFileUpload}
                      className="hidden"
                      id="file-upload"
                    />
                    <Button data-testid="upload-btn" onClick={() => fileInputRef.current?.click()} disabled={uploading}>
                      <Upload className="w-4 h-4 mr-2" />
                      {uploading ? t('uploading') : t('upload')}
                    </Button>
                  </div>
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ScrollArea className="h-[400px]">
                  {documents.length === 0 ? (
                    <div className="text-center py-12 text-slate-500">
                      <FileText className="w-16 h-16 mx-auto mb-4 text-slate-300" />
                      <p>{t('noDocuments')}</p>
                    </div>
                  ) : (
                    <div className="space-y-3">
                      {documents.map((doc) => (
                        <div key={doc.id} data-testid={`document-${doc.id}`} className="flex items-center justify-between p-4 bg-white rounded-lg border border-slate-200 hover:border-blue-300 transition-all">
                          <div className="flex items-center gap-3 flex-1">
                            <div className="w-10 h-10 rounded-lg bg-blue-100 flex items-center justify-center">
                              <FileText className="w-5 h-5 text-blue-600" />
                            </div>
                            <div>
                              <p className="font-medium text-slate-900">{doc.filename}</p>
                              <p className="text-xs text-slate-500">
                                {formatBytes(doc.file_size)} • {doc.chunk_count} {t('chunks')} • {formatDate(doc.uploaded_at)}
                              </p>
                            </div>
                          </div>
                          <Button
                            data-testid={`delete-doc-${doc.id}`}
                            variant="ghost"
                            size="sm"
                            onClick={() => handleDeleteDocument(doc.id)}
                            className="text-red-600 hover:text-red-700 hover:bg-red-50"
                          >
                            <Trash2 className="w-4 h-4" />
                          </Button>
                        </div>
                      ))}
                    </div>
                  )}
                </ScrollArea>
              </CardContent>
            </Card>
          </TabsContent>

          {/* History Tab */}
          <TabsContent value="history">
            <Card className="bg-white/60 backdrop-blur-sm border-slate-200">
              <CardHeader>
                <CardTitle className="flex items-center gap-2">
                  <MessageSquare className="w-5 h-5 text-blue-600" />
                  {t('queryHistory')}
                </CardTitle>
              </CardHeader>
              <CardContent>
                <ScrollArea className="h-[400px]">
                  {queries.length === 0 ? (
                    <div className="text-center py-12 text-slate-500">
                      <MessageSquare className="w-16 h-16 mx-auto mb-4 text-slate-300" />
                      <p>{t('noQueries')}</p>
                    </div>
                  ) : (
                    <div className="space-y-4">
                      {queries.map((q) => (
                        <div key={q.id} data-testid={`query-${q.id}`} className="p-4 bg-white rounded-lg border border-slate-200">
                          <div className="mb-3">
                            <p className="text-sm font-semibold text-blue-600 mb-1">{t('question')}:</p>
                            <p className="text-slate-900">{q.query}</p>
                          </div>
                          <div className="mb-2">
                            <p className="text-sm font-semibold text-indigo-600 mb-1">{t('answer')}:</p>
                            <p className="text-sm text-slate-700 leading-relaxed">{q.response}</p>
                          </div>
                          <p className="text-xs text-slate-400">{formatDate(q.created_at)}</p>
                        </div>
                      ))}
                    </div>
                  )}
                </ScrollArea>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}