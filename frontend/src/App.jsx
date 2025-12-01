import { useState } from 'react'
import './App.css'

function App() {
  const [websiteUrl, setWebsiteUrl] = useState('https://smarter.codes')
  const [searchQuery, setSearchQuery] = useState('AI')
  const [results, setResults] = useState([])
  const [storeMessage, setStoreMessage] = useState('')
  const [storedCount, setStoredCount] = useState(0)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [expandedHtml, setExpandedHtml] = useState({})

  const handleSearch = async () => {
    if (!searchQuery.trim()) {
      setError('Please enter a search query')
      return
    }

    if (!websiteUrl.trim()) {
      setError('Please enter a website URL')
      return
    }

    setLoading(true)
    setError(null)
    setResults([])

    try {
      const response = await fetch('http://localhost:8000/api/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: searchQuery,
          url: websiteUrl,
          top_k: 10
        })
      })
      
      if (!response.ok) {
        const errorData = await response.json()
        throw new Error(errorData.detail || 'Failed to fetch search results')
      }

      const data = await response.json()
      setResults(data.results || [])
      setStoreMessage(data.store_message || data.message || '')
      setStoredCount(data.stored_count || 0)
    } catch (err) {
      setError(err.message || 'An error occurred while searching')
      console.error('Search error:', err)
    } finally {
      setLoading(false)
    }
  }

  const toggleHtmlView = (chunkId) => {
    setExpandedHtml(prev => ({
      ...prev,
      [chunkId]: !prev[chunkId]
    }))
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSearch()
    }
  }

  return (
    <div className="app">
      <div className="container">
        <header className="header">
          <h1>Website Content Search</h1>
          <p className="subtitle">Search through website content with precision.</p>
        </header>

        <div className="search-section">
          <div className="input-group">
            <label htmlFor="website-url" className="input-label">
              <svg className="icon globe-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="12" cy="12" r="10"></circle>
                <line x1="2" y1="12" x2="22" y2="12"></line>
                <path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path>
              </svg>
              Website URL
            </label>
            <input
              id="website-url"
              type="text"
              className="input-field"
              value={websiteUrl}
              onChange={(e) => setWebsiteUrl(e.target.value)}
              placeholder="https://example.com"
            />
          </div>

          <div className="search-bar-container">
            <div className="search-input-wrapper">
              <svg className="search-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                <circle cx="11" cy="11" r="8"></circle>
                <path d="m21 21-4.35-4.35"></path>
              </svg>
              <input
                type="text"
                className="search-input"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyPress={handleKeyPress}
                placeholder="Enter your search query..."
              />
            </div>
            <button 
              className="search-button"
              onClick={handleSearch}
              disabled={loading}
            >
              {loading ? 'Searching...' : 'Search'}
            </button>
          </div>
        </div>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}
        
        {storeMessage && (
          <div className="store-message">
            {storeMessage} {storedCount ? `(${storedCount} chunks)` : ''}
          </div>
        )}
        <div className="results-section">
          <h2 className="results-title">Search Results</h2>
          
          {loading && (
            <div className="loading">Loading results...</div>
          )}

          {!loading && results.length === 0 && !error && (
            <div className="no-results">
              Enter a search query and click Search to find matching content.
            </div>
          )}

          {results.length > 0 && (
            <div className="results-list">
              {results.map((result) => (
                <div key={result.ID} className="result-item">
                  <div className="result-header">
                    <div className="result-content">
                      <h3 className="result-title">{result.text}</h3>
                      <div className="result-path">{result.path}</div>
                    </div>
                    <div className="match-badge">
                      {result.match_percentage}% match
                    </div>
                  </div>
                  
                  <div className="result-html-section">
                    <button
                      className="html-toggle"
                      onClick={() => toggleHtmlView(result.chunk_id)}
                    >
                      &lt;&gt; View HTML
                    </button>
                    {expandedHtml[result.chunk_id] && (
                      <div className="html-content">
                        <pre>{result.html || 'No HTML content available'}</pre>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

export default App

