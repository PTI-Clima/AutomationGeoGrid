export GIT_ASKPASS=/opt/airflow/dags/gitUpdate/gitpass.sh 
if [ -d $out_path ]
then
    echo "deleting $out_path"
    rm -r $out_path
fi
git clone $repo $out_path -b $branch
