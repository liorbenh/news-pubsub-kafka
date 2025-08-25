
# MongoDB
docker run -d --name mongo -p 27017:27017 mongo

# Subs - Same script - different subs
docker build -t subs ./subs

# SUB interesting
docker run -d --name sub_interesting --network host subs --topic interesting --collection interesting

# SUB not_interesting
docker run -d --name sub_not_interesting --network host subs --topic not_interesting --collection not_interesting

# PUB
docker build -t pub ./pub
docker run -d --name pub --network host pub