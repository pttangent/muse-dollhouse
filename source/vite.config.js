// a copy that needs nothing but a browser and any small web server:  npx vite build --config dollhouse/vite.config.js
import {defineConfig} from 'vite'
export default defineConfig({root:import.meta.dirname,base:'./',publicDir:false,build:{outDir:process.env.OUT??'../.work/doll/web',emptyOutDir:true,chunkSizeWarningLimit:2000}})
