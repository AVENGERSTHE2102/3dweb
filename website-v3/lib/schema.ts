import {z} from 'zod'
export const interests=['Property details','Site visit','Brochure'] as const
export const officeIds=['office-01','office-02','office-03','office-04','proposed-full-floor'] as const
export const schema=z.object({
 name:z.string().trim().min(2,'Enter your full name.').max(90).regex(/^[\p{L}\p{M}.'’ -]+$/u,'Use letters, spaces or punctuation in your name.').transform(s=>s.replace(/ +/g,' ')),
 mobile:z.string().trim().max(26).transform(s=>s.replace(/[ ()-]/g,'')).pipe(z.string().regex(/^\+?[1-9]\d{7,14}$/,'Enter 8–15 digits, including your country code if needed.')),
 email:z.union([z.literal(''),z.email().max(180)]).optional(),
 interest:z.enum(interests),
 floor:z.string().regex(/^([0-9]|)$/).optional(),office:z.union([z.literal(''),z.enum(officeIds)]).optional(),
 consent:z.literal(true,{error:'Please consent to being contacted.'}),
 website:z.literal(''),requestId:z.uuid(),
 source:z.enum(['arrival','header','details','visit','developer','final','mobile','intro','floor']),
 attribution:z.object({referrer:z.string().max(180).regex(/^[a-zA-Z0-9.:-]*$/),landing:z.string().max(120).regex(/^\/[a-zA-Z0-9/_-]*$/),...Object.fromEntries(['source','medium','campaign','content','term'].map(k=>['utm_'+k,z.string().max(80).regex(/^[\w .-]*$/).optional()]))}).strip()
}).strict()
export type Lead=z.output<typeof schema>
