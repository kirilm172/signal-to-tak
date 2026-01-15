docker run -d --name signal-cli-rest \
    -p 8080:8080 \
    -v ./signal-cli-config:/home/.local/share/signal-cli \
    -e 'MODE=normal' bbernhard/signal-cli-rest-api:latest
echo "Use http://127.0.0.1:8080/v1/qrcodelink?device_name=local to link your phone."
read -r -p "Press Enter after linking is complete to stop the container..."
docker rm -f signal-cli-rest
echo "You can now run the Signal to TAK bot."