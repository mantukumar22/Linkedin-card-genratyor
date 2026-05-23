FROM nginx:alpine

# Copy the index.html as a template
COPY index.html /usr/share/nginx/html/index.html.template

# Add a startup script to replace the backend URL placeholder
RUN echo '#!/bin/sh' > /docker-entrypoint.d/40-envsubst-backend.sh && \
    echo 'envsubst "\$BACKEND_URL" < /usr/share/nginx/html/index.html.template > /usr/share/nginx/html/index.html' >> /docker-entrypoint.d/40-envsubst-backend.sh && \
    chmod +x /docker-entrypoint.d/40-envsubst-backend.sh

# Default environment variable
ENV BACKEND_URL=http://localhost:8080

EXPOSE 80
