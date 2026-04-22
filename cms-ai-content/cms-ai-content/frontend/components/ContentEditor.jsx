import React, { useState, useEffect } from 'react';
import axios from 'axios';

const ContentEditor = () => {
  const [content, setContent] = useState({
    title: '',
    body: '',
    tags: [],
    seoTitle: '',
    seoDescription: ''
  });
  const [loading, setLoading] = useState(false);
  const [aiLoading, setAiLoading] = useState(false);
  const [allContent, setAllContent] = useState([]);

  useEffect(() => {
    fetchContent();
  }, []);

  const fetchContent = async () => {
    try {
      const response = await axios.get('/api/content');
      setAllContent(response.data);
    } catch (error) {
      console.error('Failed to fetch content:', error);
    }
  };

  const saveContent = async () => {
    if (!content.title.trim() || !content.body.trim()) {
      alert('Please fill in title and content');
      return;
    }

    try {
      setLoading(true);
      await axios.post('/api/content', content);
      alert('Content saved successfully!');
      setContent({ title: '', body: '', tags: [], seoTitle: '', seoDescription: '' });
      fetchContent();
    } catch (error) {
      console.error('Failed to save content:', error);
      alert('Failed to save content');
    } finally {
      setLoading(false);
    }
  };

  const generateWithAI = async () => {
    if (!content.title.trim()) {
      alert('Please enter a title first');
      return;
    }

    try {
      setAiLoading(true);
      const response = await axios.post('/api/ai/generate', {
        topic: content.title,
        tone: 'professional',
        length: 'long',
        target_audience: 'general'
      });

      setContent(prev => ({
        ...prev,
        body: response.data.content,
        tags: response.data.keywords || []
      }));
    } catch (error) {
      console.error('Failed to generate content:', error);
      alert('Failed to generate content');
    } finally {
      setAiLoading(false);
    }
  };

  const optimizeSEO = async () => {
    if (!content.body.trim()) {
      alert('Please enter content first');
      return;
    }

    try {
      setAiLoading(true);
      const response = await axios.post('/api/ai/seo-optimize', {
        content: content.body,
        target_keywords: content.tags
      });

      setContent(prev => ({
        ...prev,
        body: response.data.optimized_content,
        seoTitle: response.data.meta_title,
        seoDescription: response.data.meta_description
      }));

      alert('SEO suggestions applied!');
    } catch (error) {
      console.error('Failed to optimize SEO:', error);
      alert('Failed to optimize SEO');
    } finally {
      setAiLoading(false);
    }
  };

  const publishContent = async () => {
    try {
      await axios.post('/api/content/publish', content);
      alert('Content published successfully!');
      setContent({ title: '', body: '', tags: [], seoTitle: '', seoDescription: '' });
      fetchContent();
    } catch (error) {
      console.error('Failed to publish:', error);
      alert('Failed to publish content');
    }
  };

  return (
    <div className="content-editor max-w-6xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Content Management System</h1>

      <div className="grid grid-cols-3 gap-6">
        {/* Editor Panel */}
        <div className="col-span-2">
          <div className="bg-white p-6 rounded-lg shadow">
            <div className="mb-4">
              <label className="block text-sm font-semibold mb-2">Title</label>
              <input
                type="text"
                value={content.title}
                onChange={(e) => setContent({...content, title: e.target.value})}
                placeholder="Enter content title"
                className="w-full p-3 border rounded-lg"
              />
            </div>

            <div className="mb-4">
              <label className="block text-sm font-semibold mb-2">Content</label>
              <textarea
                value={content.body}
                onChange={(e) => setContent({...content, body: e.target.value})}
                placeholder="Write your content here..."
                className="w-full h-64 p-3 border rounded-lg font-mono text-sm"
              />
              <div className="mt-2 text-sm text-gray-600">
                Word count: {content.body.split(/\s+/).filter(w => w).length}
              </div>
            </div>

            <div className="mb-4">
              <label className="block text-sm font-semibold mb-2">Tags (comma separated)</label>
              <input
                type="text"
                value={content.tags.join(', ')}
                onChange={(e) => setContent({
                  ...content,
                  tags: e.target.value.split(',').map(t => t.trim())
                })}
                placeholder="e.g. AI, Technology, News"
                className="w-full p-3 border rounded-lg"
              />
            </div>

            <div className="flex gap-2 mb-4">
              <button
                onClick={generateWithAI}
                disabled={aiLoading}
                className="flex-1 px-4 py-2 bg-purple-500 text-white rounded hover:bg-purple-600 disabled:bg-gray-400"
              >
                {aiLoading ? 'Generating...' : '✨ Generate with AI'}
              </button>
              <button
                onClick={optimizeSEO}
                disabled={aiLoading}
                className="flex-1 px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 disabled:bg-gray-400"
              >
                {aiLoading ? 'Optimizing...' : '🔍 Optimize SEO'}
              </button>
            </div>

            <div className="flex gap-2">
              <button
                onClick={saveContent}
                disabled={loading}
                className="flex-1 px-4 py-2 bg-green-500 text-white rounded hover:bg-green-600 disabled:bg-gray-400"
              >
                {loading ? 'Saving...' : '💾 Save Draft'}
              </button>
              <button
                onClick={publishContent}
                disabled={loading}
                className="flex-1 px-4 py-2 bg-orange-500 text-white rounded hover:bg-orange-600 disabled:bg-gray-400"
              >
                📤 Publish
              </button>
            </div>
          </div>

          {/* SEO Preview */}
          {content.seoTitle && (
            <div className="mt-6 p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <h3 className="font-semibold mb-2">SEO Preview</h3>
              <div className="text-blue-600">{content.seoTitle}</div>
              <div className="text-sm text-gray-600">{content.seoDescription}</div>
            </div>
          )}
        </div>

        {/* Sidebar */}
        <div className="col-span-1">
          <div className="bg-white p-6 rounded-lg shadow sticky top-6">
            <h2 className="text-xl font-semibold mb-4">Content Library</h2>
            <div className="space-y-2 max-h-96 overflow-y-auto">
              {allContent.map(item => (
                <div key={item.id} className="p-3 bg-gray-50 rounded hover:bg-gray-100 cursor-pointer">
                  <p className="font-semibold text-sm">{item.title}</p>
                  <p className="text-xs text-gray-500">
                    {new Date(item.createdAt).toLocaleDateString()}
                  </p>
                </div>
              ))}
            </div>

            {/* Quick Stats */}
            <div className="mt-6 pt-6 border-t">
              <h3 className="font-semibold mb-3">Stats</h3>
              <div className="text-sm space-y-2">
                <div className="flex justify-between">
                  <span>Total Content:</span>
                  <span className="font-bold">{allContent.length}</span>
                </div>
                <div className="flex justify-between">
                  <span>Avg Read Time:</span>
                  <span className="font-bold">5 min</span>
                </div>
                <div className="flex justify-between">
                  <span>Engagement:</span>
                  <span className="font-bold text-green-600">↑ 45%</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ContentEditor;
