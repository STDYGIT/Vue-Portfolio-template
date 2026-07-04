import fs from 'fs'

const apiUrl = (process.env.VITE_API_URL || 'http://localhost:5001').replace(/\/+$/, '')
const content = `/api/* ${apiUrl}/api/:splat 200!\n`

fs.writeFileSync('public/_redirects', content)
console.log('Generated public/_redirects with target:', apiUrl)
