import { useEffect, useRef } from 'react'

declare global {
  interface Window {
    google?: any
  }
}

type Props = {
  onTokenReceived: (token: string) => void
}

export default function GoogleLoginButton({ onTokenReceived }: Props) {
  const tokenClientRef = useRef<any>(null)

  useEffect(() => {
    const clientId = import.meta.env.VITE_GOOGLE_CLIENT_ID
    if (!window.google || !clientId) return

    tokenClientRef.current = window.google.accounts.oauth2.initTokenClient({
      client_id: clientId,
      scope: 'https://www.googleapis.com/auth/drive.readonly',
      callback: (response: { access_token?: string }) => {
        if (response.access_token) {
          onTokenReceived(response.access_token)
        }
      },
    })
  }, [onTokenReceived])

  const handleLogin = () => {
    tokenClientRef.current?.requestAccessToken()
  }

  return (
    <button
      onClick={handleLogin}
      className="rounded-lg bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-700"
    >
      Connect Drive
    </button>
  )
}
