export interface FichaLocal {
  id: string;
  actualizado: string;
  calle_id: string;
  tipo: string;
  gravedad: string;
  descripcion: string;
  referencia: string;
  fecha: string;
  fotos: File[];
}
const DB = 'smb-fichas-v1';
function open(): Promise<IDBDatabase> {
  return new Promise((resolve,reject)=>{
    const request = indexedDB.open(DB,1);
    request.onupgradeneeded=()=>request.result.createObjectStore('fichas',{keyPath:'id'});
    request.onsuccess=()=>resolve(request.result);
    request.onerror=()=>reject(request.error);
    request.onblocked=()=>reject(new Error('Almacenamiento ocupado'));
  });
}
async function transaction<T>(mode: IDBTransactionMode, fn:(store:IDBObjectStore)=>IDBRequest<T>):Promise<T> {
  const db=await open();
  return new Promise((resolve,reject)=>{
    try {
      const tx=db.transaction('fichas',mode);
      const request=fn(tx.objectStore('fichas'));
      tx.oncomplete=()=>{db.close();resolve(request.result);};
      tx.onerror=tx.onabort=()=>{db.close();reject(tx.error || request.error);};
    } catch (error) {db.close();reject(error);}
  });
}
export const guardarFicha=(ficha:FichaLocal)=>transaction('readwrite',store=>store.put(ficha));
export const eliminarFicha=(id:string)=>transaction('readwrite',store=>store.delete(id));
export const listarFichas=()=>transaction<FichaLocal[]>('readonly',store=>store.getAll());
export const buscarFicha=(id:string)=>transaction<FichaLocal|undefined>('readonly',store=>store.get(id));
