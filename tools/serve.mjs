import {serve} from './browser.mjs';const s=await serve(+process.env.PORT||5173);console.log('http://localhost:'+s.address().port);
