export const fuentes = {
  municipio: 'https://gadmsmb.gob.ec/mapa-turistico/',
  mapaSMB: 'https://gadmsmb.gob.ec/wp-content/uploads/wpfd/preview_files/MAPA-SMB%28a05def2ffe22028e9db25b4e6e99543d%29.pdf',
  ministerio: 'https://historicomintur.produccion.gob.ec/san-miguel-de-los-bancos-destino-de-aventura-y-naturaleza/',
  provincia: 'https://pichinchaesturismo.com/es-ec/pichincha/san-miguel-de-los-bancos/mapas/parroquias-san-miguel-bancos-a0f1235d6',
  parque: 'https://mapeo.ccepichincha.gob.ec/wp/listing/parque-central-san-miguel-de-los-bancos/',
  iglesia: 'https://mapeo.ccepichincha.gob.ec/wp/listing/patio-techado-de-la-iglesia-matriz/',
  historia: 'https://www.elcomercio.com/actualidad/ecuador/pueblos-nombres-curiosos/',
  pdot: 'https://gadmsmb.gob.ec/images/Ley_Transparencia/LEY%20DE%20TRANSPARENCIA/2015/PDyOT__2015_2025.pdf',
  arcangel: 'https://www.vatican.va/content/john-paul-ii/es/angelus/1981/documents/hf_jp-ii_ang_19811004.html',
};
export const fotografias = {
  parque:{file:'smb-parque.webp',alt:'Parque central de San Miguel de los Bancos, plaza de ladrillo rodeada de edificios y palmeras',title:'Parque central',location:'Cabecera cantonal',credit:'Mapeo Cultural · Casa de la Cultura de Pichincha (2022)',source:fuentes.parque},
  iglesia:{file:'smb-iglesia.webp',alt:'Fachada de la Iglesia Matriz de San Miguel de los Bancos y su mural de San Miguel',title:'Iglesia Matriz',location:'Cabecera cantonal',credit:'Mapeo Cultural · Casa de la Cultura de Pichincha (2022)',source:fuentes.iglesia},
  milpe:{file:'smb-milpe.webp',alt:'Tucán del Chocó entre la vegetación de la reserva Milpe',title:'Reserva Milpe',location:'San Miguel de los Bancos',credit:'Don Henise (2015)',source:'https://commons.wikimedia.org/wiki/File:Choco_Toucan_2015-06-08_(4)_(40326771691).jpg',license:'CC BY 2.0',licenseUrl:'https://creativecommons.org/licenses/by/2.0/'},
  valle:{file:'mindo-valle.webp',alt:'Panorama desde el Bosque Protector Mindo-Nambillo, con el pueblo en el valle rodeado por montañas y bosque',title:'El valle de Mindo',location:'Mindo',credit:'The lifted lorax (2008)',source:'https://commons.wikimedia.org/wiki/File:ViewOfMindoEcuador.JPG',license:'CC BY-SA 3.0',licenseUrl:'https://creativecommons.org/licenses/by-sa/3.0/'},
  cascada:{file:'mindo-cascada.webp',alt:'Agua que corre entre rocas y bosque en Mindo-Nambillo',title:'Mindo-Nambillo',location:'Mindo',credit:'Sealio550+ (2012)',source:'https://commons.wikimedia.org/wiki/File:Waterfall_in_Mindo.JPG',license:'CC BY-SA 3.0',licenseUrl:'https://creativecommons.org/licenses/by-sa/3.0/'},
  plaza:{file:'mindo-plaza.webp',alt:'Plaza central de Mindo con vegetación y montañas al fondo',title:'El pueblo de Mindo',location:'Mindo',credit:'Arabsalam (2018)',source:'https://commons.wikimedia.org/wiki/File:Mindo_Ecuador_1098.jpg',license:'CC BY-SA 4.0',licenseUrl:'https://creativecommons.org/licenses/by-sa/4.0/'},
  panorama:{file:'mindo-panorama.webp',alt:'Vegetación y viviendas en el valle de Mindo bajo un cielo nublado',title:'Entre montañas',location:'Mindo',credit:'Nataliacartolini (2018)',source:'https://commons.wikimedia.org/wiki/File:Panorama_de_Mindo.jpg',license:'CC BY-SA 4.0',licenseUrl:'https://creativecommons.org/licenses/by-sa/4.0/'},
};
export type Foto = typeof fotografias[keyof typeof fotografias] & {license?:string;licenseUrl?:string};
export const restaurantes = [
  {name:'Mirador Río Blanco',zone:'Los Bancos',type:'Cocina ecuatoriana · Mirador',desc:'Una parada para comer mientras disfrutas del paisaje del valle del Río Blanco.',loc:'24C5+XHW, San Miguel de Los Bancos',query:'Restaurante Mirador Río Blanco San Miguel de los Bancos Ecuador',tel:'+593999444665',source:fuentes.mapaSMB},
  {name:'Comidas Típicas Guerrero',zone:'Los Bancos',type:'Comida local',desc:'Negocio incluido en el mapa turístico municipal de la cabecera cantonal.',loc:'San Miguel de los Bancos',query:'Comidas Típicas Guerrero San Miguel de los Bancos Ecuador',source:fuentes.mapaSMB},
  {name:'Restaurante La Estancia',zone:'Los Bancos',type:'Restaurante',desc:'Otra opción del directorio municipal para descubrir la oferta gastronómica local.',loc:'San Miguel de los Bancos',query:'Restaurante La Estancia San Miguel de los Bancos Ecuador',source:fuentes.mapaSMB},
  {name:'Guarumo Mindo Bar & Food',zone:'Mindo',type:'Pizzas y cocina casual',desc:'Una alternativa informal en el centro de Mindo, ideal para descansar después de recorrer el bosque.',loc:'Av. Quito, Mindo',query:'Guarumo Mindo Bar & Food Mindo Ecuador',tel:'+593983080363'},
  {name:'Restaurante Alo Original',zone:'Mindo',type:'Parrilla ecuatoriana',desc:'Cocina a la parrilla en la zona céntrica de Mindo.',loc:'Av. Quito y César Garzón, Mindo',query:'Restaurante Alo Original Mindo Ecuador',tel:'+593988105831'},
];
export const maps=(query:string)=>'https://www.google.com/maps/search/?api=1&query='+encodeURIComponent(query);
