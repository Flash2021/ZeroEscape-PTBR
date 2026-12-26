import numpy as np,cv2,sys
S=sys.argv[1];J=np.load(f'{S}/jp.npy',mmap_mode='r');A=np.load(f'{S}/en_us.npy',mmap_mode='r');o=np.lib.format.open_memmap(f'{S}/jpr.npy','w+',np.uint8,J.shape)
M=np.float32([[.98681,0,6.32],[0,.98681,3.595]])
for q in range(len(J)):o[q]=cv2.warpAffine(J[q],M,(960,544),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
o.flush();m=np.zeros((544,960),bool);m[:85]=1;m[460:]=1
e=np.array([np.abs(A[q][m].astype(int)-o[q][m]).mean() for q in range(0,2790,5)]);print('erro medio',e.mean(),'pior',[(int(i)*5,round(float(e[i]),1)) for i in np.argsort(-e)[:25]])
