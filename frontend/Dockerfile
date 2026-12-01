FROM node:24-alpine

WORKDIR /app

COPY package*.json ./

RUN npm ci

COPY . .

ENV VITE_API_URL=https://audit-backend.delightfulglacier-20688504.eastasia.azurecontainerapps.io

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
