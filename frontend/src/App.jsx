import { useState } from 'react'
import './index.css'
import ReactMarkdown from 'react-markdown'

function App() {
  const [prompt, setPrompt] = useState('')
  const [systemInstruction, setSystemInstruction] = useState('')
  const [provider, setProvider] = useState('gemini') // gemini or openai
  const [files, setFiles] = useState([]) // Array of files

  // Advanced Settings
  const [modelId, setModelId] = useState('gemini-3-pro-image-preview')
  const [imageSize, setImageSize] = useState('4K')
  const [aspectRatio, setAspectRatio] = useState('16:9')
  const [safetyFilter, setSafetyFilter] = useState('block_some')
  const [useGrounding, setUseGrounding] = useState(false)
  const [includeThoughts, setIncludeThoughts] = useState(true)
  const [numberOfImages, setNumberOfImages] = useState(1)

  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const handleFileChange = (e) => {
    if (e.target.files) {
      // Append new files to existing ones or just set them? 
      // Let's set them for now to simple standard input behavior
      setFiles(Array.from(e.target.files))
    }
  }

  const handleRemoveFile = (index) => {
    const newFiles = files.filter((_, i) => i !== index)
    setFiles(newFiles)
  }

  const generateContent = async (promptText) => {
    if (!promptText && files.length === 0 && !systemInstruction) return

    setLoading(true)
    setError(null)
    setResult(null)

    const formData = new FormData()
    formData.append('prompt', promptText || '')
    formData.append('provider', provider)

    if (systemInstruction) formData.append('system_instruction', systemInstruction)

    files.forEach((file) => {
      formData.append('files', file)
    })

    formData.append('model_id', modelId)
    formData.append('image_size', imageSize)
    formData.append('aspect_ratio', aspectRatio)
    formData.append('safety_filter', safetyFilter)
    formData.append('use_search_grounding', useGrounding)
    formData.append('include_thoughts', includeThoughts)
    formData.append('number_of_images', numberOfImages)

    try {
      const response = await fetch('http://localhost:8000/generate', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const errData = await response.json()
        throw new Error(errData.detail || 'Failed to generate content')
      }

      const data = await response.json()
      setResult(data)
    } catch (err) {
      console.error(err)
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = (e) => {
    e.preventDefault()
    generateContent(prompt)
  }

  const handleMagazineStyle = () => {
    if (!prompt) return
    const newPrompt = `Put this whole text, verbatim, into a photo of a glossy magazine article on a desk, with photos, beautiful typography design, pull quotes and brave formatting. The text: ${prompt}`
    setPrompt(newPrompt)
    generateContent(newPrompt)
  }

  return (
    <div className="container">
      <h1>GenAI Studio</h1>

      <div className="card">
        <form onSubmit={handleSubmit} className="input-group">

          <div className="settings-panel" style={{ marginBottom: '1rem', borderBottom: '1px solid #444', paddingBottom: '1rem' }}>
            <details>
              <summary style={{ cursor: 'pointer', color: '#888', marginBottom: '0.5rem' }}>Configuration & Controls</summary>
              <div className="controls-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '1rem', marginTop: '1rem' }}>

                {/* Model & Provider */}
                <div>
                  <label className="label">Provider</label>
                  <select value={provider} onChange={(e) => setProvider(e.target.value)} className="btn small-select">
                    <option value="gemini">Google Gemini</option>
                    <option value="openai">External OpenAI</option>
                  </select>
                </div>

                <div>
                  <label className="label">Model</label>
                  <select value={modelId} onChange={(e) => setModelId(e.target.value)} className="btn small-select">
                    <option value="gemini-3-pro-image-preview">Gemini 3 Pro (Preview)</option>
                    <option value="gemini-2.5-flash-image">Gemini 2.5 Flash</option>
                  </select>
                </div>

                {/* Dimensions */}
                <div>
                  <label className="label">Resolution</label>
                  <select value={imageSize} onChange={(e) => setImageSize(e.target.value)} className="btn small-select">
                    <option value="1K">1K (Standard)</option>
                    <option value="2K">2K (High)</option>
                    <option value="4K">4K (Ultra)</option>
                  </select>
                </div>

                <div>
                  <label className="label">Aspect Ratio</label>
                  <select value={aspectRatio} onChange={(e) => setAspectRatio(e.target.value)} className="btn small-select">
                    <option value="1:1">1:1 (Square)</option>
                    <option value="16:9">16:9 (Widescreen)</option>
                    <option value="4:3">4:3 (Photo)</option>
                    <option value="3:4">3:4 (Portrait)</option>
                    <option value="9:16">9:16 (Story)</option>
                    <option value="21:9">21:9 (Cinema)</option>
                  </select>
                </div>

                {/* Safety & Count */}
                <div>
                  <label className="label">Safety Filter</label>
                  <select value={safetyFilter} onChange={(e) => setSafetyFilter(e.target.value)} className="btn small-select">
                    <option value="block_none">Off (Block None)</option>
                    <option value="block_few">Low (Block Few)</option>
                    <option value="block_some">Default (Block Some)</option>
                    <option value="block_most">Strict (Block Most)</option>
                  </select>
                </div>

                <div>
                  <label className="label">Image Count: {numberOfImages}</label>
                  <input
                    type="range" min="1" max="4" value={numberOfImages}
                    onChange={(e) => setNumberOfImages(parseInt(e.target.value))}
                    style={{ width: '100%' }}
                  />
                </div>

                {/* Toggles */}
                <div style={{ gridColumn: '1 / -1', display: 'flex', gap: '2rem' }}>
                  <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', cursor: 'pointer' }}>
                    <input type="checkbox" checked={useGrounding} onChange={(e) => setUseGrounding(e.target.checked)} />
                    Enable Google Search Grounding
                  </label>
                  <label style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', cursor: 'pointer' }}>
                    <input type="checkbox" checked={includeThoughts} onChange={(e) => setIncludeThoughts(e.target.checked)} />
                    Show Thinking Process
                  </label>
                </div>

              </div>
            </details>
          </div>

          <textarea
            value={systemInstruction}
            onChange={(e) => setSystemInstruction(e.target.value)}
            placeholder="System Instructions (Optional) - Define role or style..."
            disabled={loading}
            style={{ minHeight: '60px', marginBottom: '1rem', fontSize: '0.9rem', opacity: 0.9 }}
          />

          <textarea
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            placeholder="Describe what you want to generate (Thinking process available in Gemini 3 Pro)..."
            disabled={loading}
          />

          <div className="file-section" style={{ marginBottom: '1rem' }}>
            <label htmlFor="file-upload" className="btn file-btn">
              {files.length > 0 ? `${files.length} files selected` : 'Select Reference Files / Images'}
            </label>
            <input
              type="file"
              accept="*/*"
              onChange={handleFileChange}
              disabled={loading}
              id="file-upload"
              multiple
              style={{ display: 'none' }}
            />
            {files.length > 0 && (
              <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginTop: '0.5rem' }}>
                {files.map((f, idx) => (
                  <span key={idx} style={{ background: '#333', padding: '2px 8px', borderRadius: '4px', fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '5px' }}>
                    {f.name}
                    <button type="button" onClick={() => handleRemoveFile(idx)} style={{ background: 'none', border: 'none', color: '#ff4444', cursor: 'pointer' }}>x</button>
                  </span>
                ))}
              </div>
            )}
          </div>

          <div style={{ display: 'flex', gap: '1rem', marginTop: '1rem' }}>
            <button type="submit" className="btn" disabled={loading || (!prompt && files.length === 0 && !systemInstruction)} style={{ flex: 1 }}>
              {loading ? <><span className="loading"></span>Generating...</> : 'Generate'}
            </button>
            <button
              type="button"
              className="btn"
              onClick={handleMagazineStyle}
              disabled={loading || !prompt}
              style={{ flex: 1, backgroundColor: '#a259ff' }}
            >
              Magazine Style
            </button>
          </div>
        </form>
        {error && <div style={{ color: '#ff6b6b', marginTop: '1rem' }}>Error: {error}</div>}
      </div>

      {result && (
        <div className="result-area">

          {/* Usage Stats */}
          {result.usage_metadata && (
            <div className="token-usage">
              Tokens: {result.usage_metadata.total_token_count}
            </div>
          )}

          {/* Thinking Log */}
          {result.thought_log && result.thought_log.length > 0 && (
            <div className="thought-log" style={{ background: '#1a1a1a', padding: '1rem', borderRadius: '8px', marginBottom: '1rem', borderLeft: '4px solid #a259ff' }}>
              <details>
                <summary style={{ cursor: 'pointer', fontWeight: 'bold', color: '#a259ff' }}>Thinking Process (Gemini 3 Pro)</summary>
                <div style={{ marginTop: '0.5rem', whiteSpace: 'pre-wrap', fontFamily: 'monospace', fontSize: '0.9rem', color: '#ccc' }}>
                  {result.thought_log.join('\n\n---\n\n')}
                </div>
              </details>
            </div>
          )}

          {/* Generated Images */}
          {result.images && result.images.length > 0 ? (
            <div className="image-grid">
              {result.images.map((img, index) => (
                <div key={index} className="image-card">
                  <img
                    src={`data:image/png;base64,${img}`}
                    alt={`Generated Content ${index + 1}`}
                  />
                  <div style={{ textAlign: 'center', marginTop: '0.5rem', color: '#888', fontSize: '0.8rem' }}>Image {index + 1}</div>
                </div>
              ))}
            </div>
          ) : result.image_base64 ? (
            <div>
              <img
                src={`data:image/png;base64,${result.image_base64}`}
                alt="Generated Content"
                className="generated-image"
              />
            </div>
          ) : null}

          {/* Text Output (if any) */}
          {result.text && (
            <div className="markdown-content">
              <h3>Generation Details</h3>
              <ReactMarkdown>{result.text}</ReactMarkdown>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default App
