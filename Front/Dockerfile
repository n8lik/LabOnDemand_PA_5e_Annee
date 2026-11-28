FROM node:24.22.3 as dev
WORKDIR /app

Copy package*.json ./

RUN npm install

COPY . .
RUN chown -R node:node /app
USER node
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]