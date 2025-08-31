# Deployment Notes
- Frontend: build and host on Vercel / Netlify / Render static sites.
  Use `npm run build` in frontend, then deploy the `dist` folder.

- Backend: Deploy the `backend` folder to Render or Railway as a Python service.
  Make sure to set the environment variable `MONGODB_URI`.

- Example Render steps:
  1. Create a new Web Service, connect repo, set startup command: `python app.py`.
  2. Set env var `MONGODB_URI`.
  3. Configure ports: Render will set `$PORT`. In `app.py` we read env var `PORT` or default 5000.

- For local testing use local MongoDB or MongoDB Atlas.
