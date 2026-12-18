import {origin,publish} from '../lib/book'
export default function robots(){return {rules:[{userAgent:'*',disallow:publish?['/admin','/api/']:['/']},{userAgent:'GPTBot',disallow:'/'}],sitemap:publish?origin+'/sitemap.xml':undefined}}
