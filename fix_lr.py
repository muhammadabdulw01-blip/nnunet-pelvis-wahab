import gc, nibabel as nib, numpy as np, pandas as pd
from pathlib import Path
mf=pd.read_csv('C:/pelvis_project/pediatric_20_nifti_manifest.csv')
out=Path('C:/pelvis_project/pediatric_predictions_corrected')
out.mkdir(exist_ok=True)
rows=[]
labels={1:'Sacrum',2:'Left_Hip_Bone',3:'Right_Hip_Bone',4:'Lumbar_Spine'}
for _,r in mf.iterrows():
    img=nib.load(f"C:/pelvis_project/pediatric_predictions/{r['case_id']}.nii.gz")
    arr=np.asarray(img.dataobj, dtype=np.uint8).copy()
    sac_x=np.where(arr==1)[0]
    mid_x=int(round(np.mean(sac_x))) if len(sac_x)>0 else arr.shape[0]//2
    sL=arr[:mid_x]
    sL[(sL==2)|(sL==3)]=3
    sR=arr[mid_x:]
    sR[(sR==2)|(sR==3)]=2
    nib.save(nib.Nifti1Image(arr, img.affine, img.header), out/f"{r['case_id']}.nii.gz")
    vox=float(np.prod(img.header.get_zooms()))/1000.0
    for bid,bname in labels.items():
        rows.append({'case_id':r['case_id'],'age_years':r['age_years'],'age_group':r['age_group'],'bone':bname,'vol_cm3':float((arr==bid).sum()*vox)})
    del arr, sL, sR
    gc.collect()
df=pd.DataFrame(rows)
df.to_csv('C:/pelvis_project/exp3_pediatric_volumes_corrected.csv',index=False)
print(df.groupby(['age_group','bone'])['vol_cm3'].agg(['mean','std']).round(2))
