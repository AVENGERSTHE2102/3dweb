import path from 'node:path'
export default {poweredByHeader:false,devIndicators:false,outputFileTracingRoot:path.resolve('.'),experimental:{cpus:2},async headers(){return [
{source:'/:path*',headers:[{key:'X-Content-Type-Options',value:'nosniff'},{key:'Referrer-Policy',value:'strict-origin-when-cross-origin'},{key:'X-Frame-Options',value:'DENY'},{key:'Permissions-Policy',value:'camera=(), microphone=(), geolocation=()'}]},
{source:'/assets/:path*',headers:[{key:'Cache-Control',value:'public,max-age=86400,stale-while-revalidate=604800'}]}]}}