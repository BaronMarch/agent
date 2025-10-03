Error fetching data: 

AxiosError {message: 'Network Error', name: 'AxiosError', code: 'ERR_NETWORK', config: {…}, request: XMLHttpRequest, …}code: "ERR_NETWORK"config: {transitional: {…}, adapter: Array(3), transformRequest: Array(1), transformResponse: Array(1), timeout: 10000, …}message: "Network Error"name: "AxiosError"request: XMLHttpRequest {onreadystatechange: null, readyState: 4, timeout: 10000, withCredentials: false, upload: XMLHttpRequestUpload, …}stack: "AxiosError: Network Error\n    at XMLHttpRequest.handleError (http://localhost:5173/node_modules/.vite/deps/axios.js?v=b952647e:1615:14)\n    at Axios.request (http://localhost:5173/node_modules/.vite/deps/axios.js?v=b952647e:2143:41)\n    at async Object.getProducts (http://localhost:5173/src/services/products.ts:4:22)\n    at async Promise.all (index 0)\n    at async http://localhost:5173/src/views/Products.vue:100:48"[[Prototype]]: Error



Error details: Network Error

| (anonymous) | @                          | Products.vue:272 |                                   |
| ----------- | -------------------------- | ---------------- | --------------------------------- |
|             | await in (anonymous)       |                  |                                   |
|             | (anonymous)                | @                | chunk-ZZGTGLAY.js?v=b952647e:5000 |
|             | callWithErrorHandling      | @                | chunk-ZZGTGLAY.js?v=b952647e:2295 |
|             | callWithAsyncErrorHandling | @                | chunk-ZZGTGLAY.js?v=b952647e:2302 |
|             | hook.__weh.hook.__weh      | @                | chunk-ZZGTGLAY.js?v=b952647e:4980 |
|             | flushPostFlushCbs          | @                | chunk-ZZGTGLAY.js?v=b952647e:2480 |
|             | flushJobs                  | @                | chunk-ZZGTGLAY.js?v=b952647e:2522 |
|             | Promise.then               |                  |                                   |
|             | queueFlush                 | @                | chunk-ZZGTGLAY.js?v=b952647e:2417 |
|             | queueJob                   | @                | chunk-ZZGTGLAY.js?v=b952647e:2412 |
|             | effect2.scheduler          | @                | chunk-ZZGTGLAY.js?v=b952647e:7640 |
|             | trigger                    | @                | chunk-ZZGTGLAY.js?v=b952647e:533  |
|             | endBatch                   | @                | chunk-ZZGTGLAY.js?v=b952647e:591  |
|             | notify                     | @                | chunk-ZZGTGLAY.js?v=b952647e:853  |
|             | trigger                    | @                | chunk-ZZGTGLAY.js?v=b952647e:827  |
|             | set value                  | @                | chunk-ZZGTGLAY.js?v=b952647e:1705 |
|             | finalizeNavigation         | @                | vue-router.js?v=b952647e:2677     |
|             | (anonymous)                | @                | vue-router.js?v=b952647e:2587     |
|             | Promise.then               |                  |                                   |
|             | pushWithRedirect           | @                | vue-router.js?v=b952647e:2555     |
|             | push                       | @                | vue-router.js?v=b952647e:2481     |
|             | install                    | @                | vue-router.js?v=b952647e:2836     |
|             | use                        | @                | chunk-ZZGTGLAY.js?v=b952647e:6042 |
|             | (anonymous)                | @                | main.ts:43                        |



http://localhost:8000/api/products/ net::ERR_CONNECTION_REFUSED

| dispatchXhrRequest | @                          | axios.js?v=b952647e:1672 |                                   |
| ------------------ | -------------------------- | ------------------------ | --------------------------------- |
|                    | xhr                        | @                        | axios.js?v=b952647e:1552          |
|                    | dispatchRequest            | @                        | axios.js?v=b952647e:2027          |
|                    | Promise.then               |                          |                                   |
|                    | _request                   | @                        | axios.js?v=b952647e:2230          |
|                    | request                    | @                        | axios.js?v=b952647e:2139          |
|                    | Axios.<computed>           | @                        | axios.js?v=b952647e:2267          |
|                    | wrap                       | @                        | axios.js?v=b952647e:8             |
|                    | getCategories              | @                        | products.ts:74                    |
|                    | (anonymous)                | @                        | Products.vue:254                  |
|                    | (anonymous)                | @                        | chunk-ZZGTGLAY.js?v=b952647e:5000 |
|                    | callWithErrorHandling      | @                        | chunk-ZZGTGLAY.js?v=b952647e:2295 |
|                    | callWithAsyncErrorHandling | @                        | chunk-ZZGTGLAY.js?v=b952647e:2302 |
|                    | hook.__weh.hook.__weh      | @                        | chunk-ZZGTGLAY.js?v=b952647e:4980 |
|                    | flushPostFlushCbs          | @                        | chunk-ZZGTGLAY.js?v=b952647e:2480 |
|                    | flushJobs                  | @                        | chunk-ZZGTGLAY.js?v=b952647e:2522 |
|                    | Promise.then               |                          |                                   |
|                    | queueFlush                 | @                        | chunk-ZZGTGLAY.js?v=b952647e:2417 |
|                    | queueJob                   | @                        | chunk-ZZGTGLAY.js?v=b952647e:2412 |
|                    | effect2.scheduler          | @                        | chunk-ZZGTGLAY.js?v=b952647e:7640 |
|                    | trigger                    | @                        | chunk-ZZGTGLAY.js?v=b952647e:533  |
|                    | endBatch                   | @                        | chunk-ZZGTGLAY.js?v=b952647e:591  |
|                    | notify                     | @                        | chunk-ZZGTGLAY.js?v=b952647e:853  |
|                    | trigger                    | @                        | chunk-ZZGTGLAY.js?v=b952647e:827  |
|                    | set value                  | @                        | chunk-ZZGTGLAY.js?v=b952647e:1705 |
|                    | finalizeNavigation         | @                        | vue-router.js?v=b952647e:2677     |
|                    | (anonymous)                | @                        | vue-router.js?v=b952647e:2587     |
|                    | Promise.then               |                          |                                   |
|                    | pushWithRedirect           | @                        | vue-router.js?v=b952647e:2555     |
|                    | push                       | @                        | vue-router.js?v=b952647e:2481     |
|                    | install                    | @                        | vue-router.js?v=b952647e:2836     |
|                    | use                        | @                        | chunk-ZZGTGLAY.js?v=b952647e:6042 |
|                    | (anonymous)                | @                        | main.ts:43                        |