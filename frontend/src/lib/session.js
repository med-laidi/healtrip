const KEY = 'loadout:session'

export const loadSession = () => {
  try {
    return JSON.parse(localStorage.getItem(KEY))
  } catch {
    return null
  }
}

export const saveSession = (user) => {
  try {
    user ? localStorage.setItem(KEY, JSON.stringify(user)) : localStorage.removeItem(KEY)
  } catch {
    //
  }
}