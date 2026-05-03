import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import axios from 'axios'

export default function Main() {
  const [username, setUsername] = useState('')
  const [subscriptions, setSubscriptions] = useState([])
  const [results, setResults] = useState([])
  const [searched, setSearched] = useState(false)
  const [subLoading, setSubLoading] = useState(true)
  const [searching, setSearching] = useState(false)
  const [query, setQuery] = useState({ title: '', artist: '', year: '', album: '' })
  const navigate = useNavigate()

  useEffect(() => {
    checkSession()
  }, [])

  async function checkSession() {
    try {
      const res = await axios.get('/api/session')
      if (!res.data.loggedIn) {
        navigate('/')
        return
      }
      setUsername(res.data.username)
      loadSubscriptions()
    } catch {
      navigate('/')
    }
  }

  async function loadSubscriptions() {
    setSubLoading(true)
    try {
      const res = await axios.get('/api/subscriptions')
      setSubscriptions(res.data.subscriptions || [])
    } catch {
      console.error('Failed to load subscriptions')
    } finally {
      setSubLoading(false)
    }
  }

  async function handleSearch() {
    const { title, artist, year, album } = query
    if (!title && !artist && !year && !album) {
      alert('Please fill in at least one search field')
      return
    }

    setSearching(true)
    setSearched(false)

    try {
      const res = await axios.post('/api/query', query)
      setResults(res.data.results || [])
      setSearched(true)
    } catch {
      console.error('Search failed')
    } finally {
      setSearching(false)
    }
  }

  async function handleSubscribe(song) {
    try {
      await axios.post('/api/subscribe', song)
      loadSubscriptions()
    } catch {
      console.error('Subscribe failed')
    }
  }

  async function handleRemove(title_album) {
    try {
      await axios.delete('/api/remove', { data: { title_album } })
      loadSubscriptions()
    } catch {
      console.error('Remove failed')
    }
  }

  async function handleLogout() {
    await axios.post('/api/logout')
    navigate('/')
  }

  function handleKeyPress(e) {
    if (e.key === 'Enter') handleSearch()
  }

  return (
    <>
      {/* NAVBAR */}
      <div className="navbar">
        <div className="navbar-brand">MUSIC<span>APP</span></div>
        <div className="navbar-right">
          <span className="navbar-user">
            Welcome, <strong>{username}</strong>
          </span>
          <button className="navbar-logout" onClick={handleLogout}>
            Sign out
          </button>
        </div>
      </div>

      {/* HERO */}
      <div className="hero">
        <div className="hero-glow" />
        <div className="hero-label">Your Library</div>
        <div className="hero-title">
          Discover <span>Great Music.</span>
        </div>
        <div className="hero-sub">
          Search, subscribe and build your personal collection.
        </div>
      </div>

      {/* MAIN GRID */}
      <div className="main-content">

        {/* SUBSCRIPTIONS */}
        <div className="panel">
          <div className="panel-head">
            <div className="panel-dot" />
            <div className="panel-title">My Subscriptions</div>
            {subscriptions.length > 0 && (
              <div className="panel-count">{subscriptions.length} songs</div>
            )}
          </div>
          <div className="panel-body">
            {subLoading ? (
              <div className="loading">Loading...</div>
            ) : subscriptions.length === 0 ? (
              <div className="empty-state">
                No subscriptions yet.<br />Search for songs below!
              </div>
            ) : (
              subscriptions.map((song, i) => (
                <div className="song-row" key={song.title_album}>
                  <div className="song-num">
                    {String(i + 1).padStart(2, '0')}
                  </div>
                  {song.image_url ? (
                    <img
                      src={song.image_url}
                      alt={song.artist}
                      className="song-art"
                      onError={e => e.target.style.display = 'none'}
                    />
                  ) : (
                    <div className="song-art-placeholder">♪</div>
                  )}
                  <div className="song-info">
                    <div className="song-name">{song.title}</div>
                    <div className="song-meta">
                      {song.artist} · {song.album}
                      <span className="song-year">{song.year}</span>
                    </div>
                  </div>
                  <button
                    className="btn-remove"
                    onClick={() => handleRemove(song.title_album)}
                  >
                    Remove
                  </button>
                </div>
              ))
            )}
          </div>
        </div>

        {/* SEARCH */}
        <div className="panel">
          <div className="panel-head">
            <div className="panel-dot" />
            <div className="panel-title">Search Songs</div>
          </div>
          <div className="panel-body">
            {['title', 'artist', 'year', 'album'].map(field => (
              <div className="form-group" key={field}>
                <label className="form-label">{field}</label>
                <input
                  className="form-input"
                  type="text"
                  placeholder={
                    field === 'title' ? 'e.g. Bad Blood' :
                    field === 'artist' ? 'e.g. Taylor Swift' :
                    field === 'year' ? 'e.g. 1974' :
                    'e.g. Fearless'
                  }
                  value={query[field]}
                  onChange={e => setQuery({ ...query, [field]: e.target.value })}
                  onKeyPress={handleKeyPress}
                />
              </div>
            ))}
            <button
              className="btn-search"
              onClick={handleSearch}
              disabled={searching}
            >
              {searching ? 'Searching...' : 'Search'}
            </button>
          </div>
        </div>

        {/* RESULTS */}
        {searched && (
          <div className="panel panel-full">
            <div className="panel-head">
              <div className="panel-dot" />
              <div className="panel-title">Results</div>
              {results.length > 0 && (
                <div className="panel-count">{results.length} found</div>
              )}
            </div>
            <div className="panel-body">
              {results.length === 0 ? (
                <div className="no-result">
                  No result is retrieved. Please query again
                </div>
              ) : (
                results.map((song, i) => (
                  <div className="song-row" key={song.title_album}>
                    <div className="song-num">
                      {String(i + 1).padStart(2, '0')}
                    </div>
                    {song.image_url ? (
                      <img
                        src={song.image_url}
                        alt={song.artist}
                        className="song-art"
                        onError={e => e.target.style.display = 'none'}
                      />
                    ) : (
                      <div className="song-art-placeholder">♪</div>
                    )}
                    <div className="song-info">
                      <div className="song-name">{song.title}</div>
                      <div className="song-meta">
                        {song.artist} · {song.album}
                        <span className="song-year">{song.year}</span>
                      </div>
                    </div>
                    <button
                      className="btn-subscribe"
                      onClick={() => handleSubscribe(song)}
                    >
                      + Subscribe
                    </button>
                  </div>
                ))
              )}
            </div>
          </div>
        )}
      </div>
    </>
  )
}