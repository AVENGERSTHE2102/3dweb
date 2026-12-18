import {paths,origin,publish} from '../lib/book'
export default function sitemap(){return publish?Object.keys(paths).filter(x=>!['terms','privacy','disclosures','site-visit','contact'].includes(x)).map(x=>({url:origin+'/'+x})):[]}
