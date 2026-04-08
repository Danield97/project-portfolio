# syntax=docker/dockerfile:1
FROM alpine:3.14
FROM python:3.10

# Set the working directory
WORKDIR /app

# Copy the requirements file
COPY . .

RUN apt-get update && apt-get install

RUN apt-get install python3-pip -y --force-yes

RUN pip3 install --upgrade pip

# Install the dependencies
RUN pip3 install -r requirements.txt

#RUN chmod +x /scripts/run_with_lock.sh


# Run the application
CMD ["python", "server.py"]