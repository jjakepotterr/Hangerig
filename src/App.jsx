import { useEffect, useMemo, useState } from 'react'
import './App.css'

const ALPHABET = 'abcdefghijklmnopqrstuvwxyz'.split('')

function App() {
  const [gameId, setGameId] = useState('')
  const [state, setState] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const guessedLetters = useMemo(() => {
    if (!state) {
      return new Set()
    }
    return new Set([...(state.correctLetters || []), ...(state.missedLetters || [])])
  }, [state])

  async function startNewGame() {
    setLoading(true)
    setError('')

    try {
      const response = await fetch('/api/new-game', { method: 'POST' })
      if (!response.ok) {
        throw new Error('Unable to start a new game.')
      }

      const data = await response.json()
      setGameId(data.gameId)
      setState(data.state)
    } catch (err) {
      setError(err.message || 'Server error while starting game.')
    } finally {
      setLoading(false)
    }
  }

  async function handleGuess(letter) {
    if (!gameId || !state || state.gameIsDone || guessedLetters.has(letter)) {
      return
    }

    setError('')

    try {
      const response = await fetch('/api/guess', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ gameId, letter }),
      })

      if (!response.ok) {
        throw new Error('Unable to submit guess.')
      }

      const data = await response.json()
      setState(data.state)
    } catch (err) {
      setError(err.message || 'Server error while guessing.')
    }
  }

  useEffect(() => {
    startNewGame()
  }, [])

  return (
    <main className="app-shell">
      <section className="card">
        <header className="header-row">
          <div>
            <h1>Hangman</h1>
            <p className="subtitle">Python logic + React interface</p>
          </div>
          <button className="new-game-button" type="button" onClick={startNewGame}>
            New Game
          </button>
        </header>

        {loading && <p>Loading game...</p>}

        {error && <p className="error-text">{error}</p>}

        {!loading && state && (
          <>
            <pre className="hangman-art">{state.hangmanPic}</pre>

            <p className="word-display">{state.maskedWord}</p>

            <div className="status-row">
              <p>Remaining guesses: {state.remainingGuesses}</p>
              <p>Missed: {(state.missedLetters || []).join(', ') || 'none'}</p>
            </div>

            <p className="message-text">{state.message}</p>

            {state.gameIsDone && (
              <p className="result-text">{state.didWin ? 'You won.' : 'You lost.'}</p>
            )}

            <div className="keyboard" role="group" aria-label="Letter keys">
              {ALPHABET.map((letter) => (
                <button
                  key={letter}
                  type="button"
                  className="letter-button"
                  onClick={() => handleGuess(letter)}
                  disabled={state.gameIsDone || guessedLetters.has(letter)}
                >
                  {letter.toUpperCase()}
                </button>
              ))}
            </div>
          </>
        )}

        <p className="game-id">Game id: {gameId || 'n/a'}</p>
      </section>
    </main>
  )
}

export default App
