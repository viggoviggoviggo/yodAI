# Finds LATEST build, independent of fail or success!
echo -e "App\t Worker\t  Frontend"

echo -e "$(git log -1 --format=%h --abbrev=8 -- app ../.gitlab-ci.yml) $(git log -1 --format=%h --abbrev=8 -- worker ../.gitlab-ci.yml) $(git log -1 --format=%h --abbrev=8 -- frontend ../.gitlab-ci.yml)"


exit 1 
echo -e "App:\t $(git log -1 --format=%h --abbrev=8 -- app ../.gitlab-ci.yml)"
echo -e "Worker:\t $(git log -1 --format=%h --abbrev=8 -- worker ../.gitlab-ci.yml)"
echo -e "Front:\t $(git log -1 --format=%h --abbrev=8 -- frontend ../.gitlab-ci.yml)"
