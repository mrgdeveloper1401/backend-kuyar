FROM nextdoor_nginx

COPY /dockerfile/prod/nginx/nginx.conf /etc/nginx/nginx.conf

ENTRYPOINT ["nginx", "-g", "daemon off;"]