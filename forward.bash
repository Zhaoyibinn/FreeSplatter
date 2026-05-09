scans=(office0 office1 office2 office3 office4 room0 room1 room2)

python main.py --output_dir ./outputs_replica_vgvggt --data_root_dir /home/zhaoyibin/3DRE/3DGS/FatesGS/Replica/VGVGGT/replica_freesplatter 

for scan in "${scans[@]}"
do  

    python trans2colmap.py --scan $scan --root_path ./outputs_replica_vgvggt
    python copy2colmap.py --scan $scan --root_path /home/zhaoyibin/3DRE/3DGS/FatesGS/Replica/VGVGGT/replica_freesplatter --output_dir ./outputs_replica_vgvggt
done
