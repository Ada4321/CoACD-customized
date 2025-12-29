IN_FILE=$1
OUT_FILE=$2

cd /home/hez2/code/CoACD-customized/

./build/main --multi-obj-files -i ${IN_FILE} -o ${OUT_FILE} -t 0.05