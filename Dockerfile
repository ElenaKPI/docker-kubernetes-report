# Образ звітного вебзастосунку: статичні файли роздає nginx
FROM nginx:stable-alpine

# сторінка, стилі, скрипт і зображення
COPY index.html /usr/share/nginx/html/index.html
COPY assets /usr/share/nginx/html/assets
COPY img /usr/share/nginx/html/img

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
