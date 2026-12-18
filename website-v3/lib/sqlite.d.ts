// Subset of Node 24's built-in sqlite API used here. The installed Node 20 definitions predate it.
declare module 'node:sqlite' {
 export class DatabaseSync {
  constructor(path:string)
  exec(sql:string):void
  prepare(sql:string):{get(...params:(string|number)[]):Record<string,unknown>|undefined;run(...params:(string|number)[]):unknown}
 }
}