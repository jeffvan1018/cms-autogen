FROM node:18-alpine

# Installing libvips-dev and compilation tools for sharp Compatibility
RUN apk update && apk add --no-cache build-base gcc autoconf automake zlib-dev libpng-dev nasm bash vips-dev

ARG NODE_ENV=development
ENV NODE_ENV=${NODE_ENV}

WORKDIR /opt/

# We only copy package.json first to cache layer
COPY package.json ./
RUN npm install

WORKDIR /opt/app
COPY . .

RUN npm run build
EXPOSE 1337

CMD ["npm", "run", "develop"]
