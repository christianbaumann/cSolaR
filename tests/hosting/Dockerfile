# The web host of the tests: Apache with .htaccess files, TLS and PHP 8.3.
FROM php:8.3-apache
# The apache image is built without php-cgi; the command line image of the same PHP has it.
COPY --from=php:8.3-cli /usr/local/bin/php-cgi /usr/local/bin/php-cgi
RUN docker-php-ext-install pdo_mysql \
    && openssl req -x509 -newkey rsa:2048 -nodes -days 3650 -subj /CN=localhost \
        -keyout /etc/ssl/private/ssl-cert-snakeoil.key \
        -out /etc/ssl/certs/ssl-cert-snakeoil.pem \
    && a2enmod rewrite ssl \
    && a2ensite default-ssl \
    && printf '<Directory /var/www/html>\nOptions Indexes FollowSymLinks\nAllowOverride All\n</Directory>\n' \
        > /etc/apache2/conf-enabled/hosting.conf \
    # PHP as a CGI program, as some hosts run it; switched on when a container starts.
    && printf 'Action application/x-httpd-php /php-cgi/php-cgi\nScriptAlias /php-cgi/ /usr/local/bin/\n<Directory /usr/local/bin>\nRequire all granted\n</Directory>\n' \
        > /etc/apache2/cgi-php.conf
