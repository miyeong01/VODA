# ==============================================================================
# 1. [기본 경로 설정] 절대 경로 대신 변수를 활용해 유연하게 관리
# ==============================================================================
data_root = 'data/processed/croped_video/'  # 데이터셋 루트 (상대 경로)
work_dir = 'models/checkpoints/tsm_theft_detection' # 학습 결과 저장소

# 어노테이션 파일 경로
ann_file_train = data_root + 'train.txt'
ann_file_val = data_root + 'val.txt'
# 테스트셋이 따로 없다면 검증셋을 사용
ann_file_test = data_root + 'val.txt' 

# 사전 학습된 모델 (전이 학습용)
load_from = 'models/pretrained/tsn_imagenet-pretrained.pth'


# ==============================================================================
# 2. [모델 아키텍처] TSM (ResNet50 Backbone)
# ==============================================================================
model = dict(
    type='Recognizer2D',
    backbone=dict(
        type='ResNetTSM',
        pretrained='torchvision://resnet50',
        depth=50,
        norm_eval=False,
        shift_div=8),
    cls_head=dict(
        type='TSMHead',
        num_classes=2,     # [중요] 클래스 개수 (Normal vs Theft)
        in_channels=2048,
        spatial_type='avg',
        consensus=dict(type='AvgConsensus', dim=1),
        dropout_ratio=0.5,
        init_std=0.001,
        is_shift=True,
        average_clips='prob'),
    data_preprocessor=dict(
        type='ActionDataPreprocessor',
        mean=[123.675, 116.28, 103.53],
        std=[58.395, 57.12, 57.375]),
    train_cfg=None,
    test_cfg=None)


# ==============================================================================
# 3. [데이터 파이프라인] 전처리 및 증강 정의
# ==============================================================================
# 공통 설정
file_client_args = dict(io_backend='disk')

train_pipeline = [
    dict(type='DecordInit', **file_client_args),
    dict(type='SampleFrames', clip_len=1, frame_interval=1, num_clips=8),
    dict(type='DecordDecode'),
    dict(type='Resize', scale=(-1, 256)),
    dict(type='RandomResizedCrop'),
    dict(type='Resize', scale=(224, 224), keep_ratio=False),
    dict(type='Flip', flip_ratio=0.5),
    dict(type='FormatShape', input_format='NCHW'),
    dict(type='PackActionInputs')
]

val_pipeline = [
    dict(type='DecordInit', **file_client_args),
    dict(type='SampleFrames', clip_len=1, frame_interval=1, num_clips=8, test_mode=True),
    dict(type='DecordDecode'),
    dict(type='Resize', scale=(-1, 256)),
    dict(type='CenterCrop', crop_size=224),
    dict(type='FormatShape', input_format='NCHW'),
    dict(type='PackActionInputs')
]

test_pipeline = val_pipeline  # 테스트도 검증과 동일하게 처리


# ==============================================================================
# 4. [데이터 로더] 학습/검증/테스트 데이터셋 연결
# ==============================================================================
train_dataloader = dict(
    batch_size=8,
    num_workers=2,
    persistent_workers=True,
    dataset=dict(
        type='VideoDataset',
        ann_file=ann_file_train,
        data_prefix=dict(video=data_root),
        pipeline=train_pipeline))

val_dataloader = dict(
    batch_size=8,
    num_workers=2,
    persistent_workers=True,
    dataset=dict(
        type='VideoDataset',
        ann_file=ann_file_val,
        data_prefix=dict(video=data_root),
        pipeline=val_pipeline,
        test_mode=True))

test_dataloader = dict(
    batch_size=8,
    num_workers=2,
    persistent_workers=True,
    dataset=dict(
        type='VideoDataset',
        ann_file=ann_file_test,
        data_prefix=dict(video=data_root),
        pipeline=test_pipeline,
        test_mode=True))


# ==============================================================================
# 5. [학습 전략] Optimizer, Scheduler, Hooks
# ==============================================================================
# 평가 지표
val_evaluator = dict(type='AccMetric')
test_evaluator = val_evaluator

# 학습 루프 설정
train_cfg = dict(
    type='EpochBasedTrainLoop', 
    max_epochs=20, 
    val_begin=1, 
    val_interval=1
)
val_cfg = dict(type='ValLoop')
test_cfg = dict(type='TestLoop')

# 최적화 도구 (Optimizer)
optim_wrapper = dict(
    optimizer=dict(type='SGD', lr=0.001, momentum=0.9, weight_decay=0.0001),
    clip_grad=dict(max_norm=20, norm_type=2),
    constructor='TSMOptimWrapperConstructor',
    paramwise_cfg=dict(fc_lr5=True)
)

# 학습률 스케줄러 (Learning Rate Scheduler)
param_scheduler = [
    dict(
        type='MultiStepLR',
        begin=0,
        end=50,
        by_epoch=True,
        milestones=[20, 40],
        gamma=0.1)
]


# ==============================================================================
# 6. [런타임 설정] 로깅, 비주얼라이저 등
# ==============================================================================
default_scope = 'mmaction'
default_hooks = dict(
    runtime_info=dict(type='RuntimeInfoHook'),
    timer=dict(type='IterTimerHook'),
    logger=dict(type='LoggerHook', interval=5, ignore_last=False),
    param_scheduler=dict(type='ParamSchedulerHook'),
    checkpoint=dict(type='CheckpointHook', interval=5, save_best='auto', max_keep_ckpts=3),
    sampler_seed=dict(type='DistSamplerSeedHook'),
    sync_buffers=dict(type='SyncBuffersHook')
)

env_cfg = dict(
    cudnn_benchmark=False,
    mp_cfg=dict(mp_start_method='fork', opencv_num_threads=0),
    dist_cfg=dict(backend='nccl')
)

log_processor = dict(type='LogProcessor', window_size=20, by_epoch=True)

vis_backends = [dict(type='LocalVisBackend')]
visualizer = dict(type='ActionVisualizer', vis_backends=vis_backends)
log_level = 'INFO'
resume = False