# look.sh <out> [weather]: the eight places whose light and ground I judge changes by
python3 Tools/u.py build && python3 Tools/u.py play 2 && bash Tools/views.sh $1 "150,60|200|11" "150,60|200|15" "-150,80|90|9" "-120,-140|40|17.6" "60,-180|300|12" "200,-60|250|18.3" "0,150|180|13" "-220,0|80|21"
